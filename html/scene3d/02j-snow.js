// html/scene3d/02j-snow.js — snow that lies (V4.83, F394).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// Until V4.83 January was the summer yard painted white: one flat tone from the
// house to the street, the green leaves of a strawberry lying on it. Snow has
// thickness, and that is most of what is seen of it:
//
//   * it BURIES what is lower than it, and a stem comes up out of it. So it is a
//     solid layer over the ground and not paint on it, and the plants need know
//     nothing of it;
//   * it is SHOVELLED: a walk, a drive and a street are cut through it, with a
//     bank along each side and a little left behind the shovel (SNOW_SWEPT);
//   * it lies UNEVENLY, and every reason here is one a person can go out and
//     look at: thin under a spruce, whose boughs hold it, and along a wall, under
//     the eaves; deep among standing stems, which catch it (P5: the reason to
//     leave them up); heaped along a fence.
//
// How deep it lies is the scene's to say (`scene.season.snow_m`,
// src/scene_season.py: a typical winter's, by estimate) and so is whether. It
// is lit as the ground is, from a square of its own (GROUND_OF.snow, 02g).
//
//   snowTopAt(x, y)   how far over the ground its top is, 0 where there is none.
//                     What lies on top asks: an animal, a ring round a plant.
//                     terrainHeightAt stays the ground's, where the plants stand.
//   buildSnow(group, sc)      and on what is raised: snowOnRoofs(group, roofs)
//
// Stylised detail keeps the painted white, as every ground does.

// What is kept clear, and what is made of: `left` the share the shovel leaves.
// A path or a patio nobody said more of is drawn as concrete in its own colour.
const SNOW_SWEPT = {
  path:      { look: 'concrete', tint: [1.0, 0.95, 0.87], left: 0.36 },
  patio:     { look: 'concrete', left: 0.36 },
  concrete:  { look: 'concrete', left: 0.36 },
  asphalt:   { look: 'asphalt', left: 0.4 },
  gravel_drive: { look: 'gravel', left: 0.72 },             // ploughed, and packed (layAs)
  pavers:    { look: 'pavers', left: 0.38 },
  flagstone: { look: 'flagstone', left: 0.42 },
  sidewalk:  { look: 'sidewalk', left: 0.42 },
  road:      { look: 'road', left: 0.62 },
};
const SNOW_LIES = { step: 0.28, most: 15000, beyond: 14, walk: 1.6, fade: 6, steep: 0.07, under: 0.05 };
const _snowSmooth = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };

// ── how deep, where ─────────────────────────────────────────────────────────

let _snow = null;             // the winter being drawn: {deep, waves, field, swept}
// How much lies on what stands over the ground: along the top of a limb
// (02f-bark.js), on a spruce's boughs (22f-spraylook.js). 0 but in winter.
const SNOW_ON = { value: 0 };

function snowDeep(sc) {
  if (!seasonSnow(sc && sc.month)) return 0;
  const said = sceneSeason && sceneSeason.snow_m;
  return said === undefined || said === null ? 0.15 : Math.max(0, said);
}

// The nearest edge of any of `rings` to a place, and whether it is inside one.
// Null where none comes within `reach`.
function _snowEdge(rings, x, y, reach) {
  let best = null, inside = false;
  for (const r of rings) {
    if (x < r.x0 - reach || x > r.x1 + reach || y < r.y0 - reach || y > r.y1 + reach) continue;
    const q = r.ring; let odd = false;
    for (let i = 0, j = q.length - 1; i < q.length; j = i++) {
      const [ax, ay] = q[j], [bx, by] = q[i], ex = bx - ax, ey = by - ay;
      if ((ay > y) !== (by > y) && x < ex * (y - ay) / ey + ax) odd = !odd;
      if (r.goesOn && r.goesOn[i]) continue;
      const t = Math.min(1, Math.max(0, ((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey || 1))), px = ax + ex * t, py = ay + ey * t, d = Math.hypot(x - px, y - py);
      if (!best || d < best.d) best = { d, px, py, room: r.room };
    }
    inside = inside || odd;
  }
  if (best) best.inside = inside;
  return best || (inside ? { d: Infinity, px: x, py: y, inside } : null);
}
// A street is shovelled in pieces, and where one goes on in the next there is no edge, nor a bank (V5.13).
function _snowGoesOn(rings) {
  const has = (r, x, y) => x > r.x0 && x < r.x1 && y > r.y0 && y < r.y1 && _inRing(x, y, r.ring);
  for (const r of rings) {
    const q = r.ring, way = q.reduce((s, p, i) => { const n = q[(i + 1) % q.length]; return s + p[0] * n[1] - n[0] * p[1]; }, 0) > 0 ? 1 : -1;
    r.goesOn = q.map((b, i) => { const a = q[(i || q.length) - 1], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, x = (a[0] + b[0]) / 2 + way * dy / l * 0.03, y = (a[1] + b[1]) / 2 - way * dx / l * 0.03; return rings.some((o) => o !== r && has(o, x, y)); });
  }
}
function _snowRing(ring) {
  const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]);
  return { ring, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
}

// What is shovelled: the walks and drives of the yard, its doorsteps, and the street.
function snowSwept(sc) {
  const out = [], add = (ring) => { if (ring && ring.length > 2) out.push(_snowRing(ring)); };
  for (const s of sc.surfaces || []) if (SNOW_SWEPT[layAs(s, sc.month)] && !(s.lift_m > 0)) add(s.ring);
  if (typeof doorSteps === 'function') doorSteps(sc).forEach(add);
  if (typeof shelterRooms === 'function') for (const ring of shelterRooms(sc)) { add(ring); out[out.length - 1].room = true; }       // none lies on a floor under a roof (02y-shelter.js)
  for (const [, ring] of streetLies(sc)) add(ring);           // 02u-street.js
  return out;
}

// The lie of it over the yard, on a grid: what each thing in it does to the
// depth. Past the grid it lies as it would in a field.
function* snowFieldSteps(sc, deep) {
  const b = sc.focus || sc.bounds, pad = 2, w = b.max_x - b.min_x + 2 * pad, h = b.max_y - b.min_y + 2 * pad;
  const step = Math.max(SNOW_LIES.step, Math.sqrt(w * h / SNOW_LIES.most)), nx = Math.ceil(w / step) + 1, ny = Math.ceil(h / step) + 1, x0 = b.min_x - pad, y0 = b.min_y - pad;
  const kept = new Float32Array(nx * ny).fill(1), caught = new Float32Array(nx * ny), heap = new Float32Array(nx * ny);
  const near = (x, y, r, fn) => {
    const i0 = Math.max(0, Math.ceil((x - r - x0) / step)), i1 = Math.min(nx - 1, Math.floor((x + r - x0) / step)), j0 = Math.max(0, Math.ceil((y - r - y0) / step)), j1 = Math.min(ny - 1, Math.floor((y + r - y0) / step));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const d = Math.hypot(x0 + i * step - x, y0 + j * step - y); if (d < r) fn(j * nx + i, d / r); }
  };
  for (const p of (sc.plants || []).filter(standing)) {
    const woody = /tree|shrub/.test(p.plant_type || ''), ever = /evergreen/.test(p.foliage_type || ''), tall = p.height_m || 0.3, r = Math.max(0.15, (p.canopy_m || 0.4) / 2);
    if (p.plant_type === 'tree' && ever) near(p.x, p.y, r * 1.1 + 0.2, (k, t) => { kept[k] = Math.min(kept[k], 0.08 + 0.92 * _snowSmooth(t * 1.7 - 0.7)); });
    else if (p.plant_type === 'tree') near(p.x, p.y, 0.55, (k, t) => { kept[k] = Math.min(kept[k], 0.6 + 0.4 * _snowSmooth(t)); });
    // A yucca's swords let it fall between them, and it lies thin about their foot (iNaturalist photograph 250180552, V5.19).
    else if (p.drawn && p.drawn.body === 'swords') near(p.x, p.y, r * 0.8, (k, t) => { kept[k] = Math.min(kept[k], 0.4 + 0.6 * _snowSmooth(t)); });
    // A low bush is a mound; standing stems slow the wind, and it drops what it carries.
    else if (woody && ever && tall < 1.2) near(p.x, p.y, r * 1.15, (k, t) => { heap[k] = Math.max(heap[k], Math.min(tall * 0.75, deep * 1.2) * (1 - _snowSmooth(t))); });
    else if (tall > deep * 1.2) near(p.x, p.y, r * 1.3 + 0.1, (k, t) => { caught[k] = Math.max(caught[k], (woody ? 1 : 0.75) * (1 - _snowSmooth(t))); });
  }
  // Under a deck that stands at a height little of it gets in (V5.42, 02ya-deck.js).
  for (const s of (sc.surfaces || []).filter((q) => q.level && (q.ring || []).length > 2)) {
    const r = [_snowRing(s.ring)], i0 = Math.max(0, Math.ceil((r[0].x0 - x0) / step)), i1 = Math.min(nx - 1, Math.floor((r[0].x1 - x0) / step)), j0 = Math.max(0, Math.ceil((r[0].y0 - y0) / step)), j1 = Math.min(ny - 1, Math.floor((r[0].y1 - y0) / step));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const e = _snowEdge(r, x0 + i * step, y0 + j * step, 0.01), k = j * nx + i; if (e && e.inside) kept[k] = Math.min(kept[k], 0.1 + 0.9 * _snowSmooth(Math.max(0, 1 - e.d / (0.25 + s.lift_m * 0.5)))); }
  }
  const walls = (sc.buildings || []).filter((s) => s.kind !== 'canopy' && s.ring && s.ring.length > 2).map((s) => _snowRing(s.ring));
  const lines = (sc.lines || []).filter((s) => s.kind !== 'strip' && s.kind !== 'frame' && (s.points || []).length > 1).map((s) => { const r = _snowRing(s.points); r.open = true; return r; });
  const out = new Float32Array(nx * ny);
  for (let j = 0, k = 0; j < ny; j++) for (let i = 0; i < nx; i++, k++) {
    if (!i && j % 12 === 0) yield;
    const x = x0 + i * step, y = y0 + j * step, w1 = walls.length && _snowEdge(walls, x, y, 0.8), l = lines.length && _snowAlong(lines, x, y, 1.4);
    out[k] = kept[k] * (1 + 0.4 * caught[k]) * (w1 && !w1.inside ? 0.5 + 0.5 * _snowSmooth(w1.d / 0.8) : 1) * (l < 1.4 ? 1 + 0.45 * (1 - _snowSmooth(l / 1.4)) : 1) + heap[k] / Math.max(deep, 0.01);
  }
  return { x0, y0, step, nx, ny, out };
}
function _snowAlong(lines, x, y, reach) {
  let best = reach;
  for (const r of lines) {
    if (x < r.x0 - reach || x > r.x1 + reach || y < r.y0 - reach || y > r.y1 + reach) continue;
    for (let i = 1; i < r.ring.length; i++) {
      const [ax, ay] = r.ring[i - 1], ex = r.ring[i][0] - ax, ey = r.ring[i][1] - ay, t = Math.min(1, Math.max(0, ((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey || 1)));
      best = Math.min(best, Math.hypot(x - ax - ex * t, y - ay - ey * t));
    }
  }
  return best;
}

// Metres of snow at a place nothing was shovelled from.
function _snowLying(s, x, y) {
  const f = s.field, u = (x - f.x0) / f.step, v = (y - f.y0) / f.step; let k = 1;
  if (u > 0 && v > 0 && u < f.nx - 1 && v < f.ny - 1) {
    const i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, o = j * f.nx + i;
    k = (f.out[o] * (1 - a) + f.out[o + 1] * a) * (1 - b) + (f.out[o + f.nx] * (1 - a) + f.out[o + f.nx + 1] * a) * b;
  }
  // The wind's own heaps and hollows, three metres long and less than one.
  return s.deep * k * (0.72 + 0.56 * s.waves[0](x / 51, y / 51)) + Math.min(1, s.deep / 0.1) * 0.05 * (s.waves[1](x / 23, y / 23) - 0.5);
}
function snowLies() { return !!_snow; }
function snowTopAt(x, y) {
  if (!_snow) return 0;
  const e = _snow.swept.length && _snowEdge(_snow.swept, x, y, 0.5);
  return e && e.inside ? 0.01 : Math.max(0, _snowLying(_snow, x, y));
}

// ── the layer ───────────────────────────────────────────────────────────────

// Whether any of what is shovelled reaches into a square.
function _snowReached(rings, x0, y0, x1, y1) {
  return rings.some((r) => {
    if (x1 < r.x0 || x0 > r.x1 || y1 < r.y0 || y0 > r.y1) return false;
    const q = r.ring; let odd = false;
    for (let i = 0, j = q.length - 1; i < q.length; j = i++) {
      const [ax, ay] = q[j], dx = q[i][0] - ax, dy = q[i][1] - ay, over = (d, lo, hi) => (d ? [Math.min(lo / d, hi / d), Math.max(lo / d, hi / d)] : lo <= 0 && hi >= 0 ? [0, 1] : [1, 0]);
      const u = over(dx, x0 - ax, x1 - ax), v = over(dy, y0 - ay, y1 - ay);
      if (Math.max(0, u[0], v[0]) <= Math.min(1, u[1], v[1])) return true;
      if ((ay > y0) !== (q[i][1] > y0) && x0 < dx * (y0 - ay) / dy + ax) odd = !odd;
    }
    return odd;
  });
}

// Where its corners stand along one axis: even over the yard, then wider and wider.
function _snowLines(a, b, step, lo, hi) {
  const out = [], n = Math.max(1, Math.round((b - a) / step));
  for (let i = 0; i <= n; i++) out.push(a + (b - a) * i / n);
  for (let s = step * 1.25; out[0] > lo; s *= 1.25) out.unshift(out[0] - s);
  for (let s = step * 1.25; out[out.length - 1] < hi; s *= 1.25) out.push(out[out.length - 1] + s);
  return out;
}

function buildSnow(group, sc) { return atOnce(snowSteps(group, sc)); }       // 04-quality.js
function* snowSteps(group, sc) {
  _snow = null;
  const deep = snowDeep(sc), b = sc.focus || sc.bounds;
  SNOW_ON.value = QUALITY > 0 && deep > 0.01 ? 0.8 : 0;
  if (!(deep > 0.01) || !b || QUALITY === 0 || typeof groundMaterial !== 'function') return null;
  const mat = snowMat('snow');
  if (!mat) return null;
  const swept = snowSwept(sc), s = _snow = { deep, swept, waves: [groundWave(91, 17), groundWave(92, 29)], field: yield* snowFieldSteps(sc, deep) };
  const L = SNOW_LIES, step = s.field.step, t = sc.terrain || null;
  // Even squares as far as the yard's own walk goes along it (V5.13): the bank there is cut to it.
  const to = sc.street && sc.street.sidewalk ? (sc.street.bearing || 0) * Math.PI / 180 : null, by = (v) => 1 + (to === null ? 0 : L.walk * Math.max(0, v));
  const xs = _snowLines(b.min_x - by(-Math.sin(to)), b.max_x + by(Math.sin(to)), step, b.min_x - L.beyond, b.max_x + L.beyond), ys = _snowLines(b.min_y - by(-Math.cos(to)), b.max_y + by(Math.cos(to)), step, b.min_y - L.beyond, b.max_y + L.beyond);
  // Past them the squares grow wider than a walk is, and a bank cut out of those is a saw. So none lies in a square that
  // the street reaches into: it comes down to it, and the ground there is white as well.
  const nx = xs.length, ny = ys.length, wide = (at, i) => i < 0 || i + 1 >= at.length || at[i + 1] - at[i] > step * 1.1, near = swept.filter((r) => r.x1 > xs[0] && r.x0 < xs[nx - 1] && r.y1 > ys[0] && r.y0 < ys[ny - 1]);
  _snowGoesOn(near);
  const bare = new Uint8Array(nx * ny), low = new Uint8Array(nx * ny);
  if (near.length) for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) {
    if (!(wide(xs, i) || wide(ys, j)) || !_snowReached(near, xs[i], ys[j], xs[i + 1], ys[j + 1])) continue;
    const k = j * nx + i; bare[k] = low[k] = low[k + 1] = low[k + nx] = low[k + nx + 1] = 1;
  }
  yield;
  const pos = new Float32Array(nx * ny * 3), uv = new Float32Array(nx * ny * 2), gone = new Uint8Array(nx * ny), idx = [];
  for (let j = 0, k = 0; j < ny; j++) for (let i = 0; i < nx; i++, k++) {
    if (!i && j % 6 === 0) yield;
    let x = xs[i], y = ys[j], high, downX = 0, downY = 0;
    const cell = Math.max(xs[Math.min(nx - 1, i + 1)] - xs[Math.min(nx - 2, i)], ys[Math.min(ny - 1, j + 1)] - ys[Math.min(ny - 2, j)]), rim = Math.min(i, j, nx - 1 - i, ny - 1 - j) === 0;
    const own = !((wide(xs, i) && wide(xs, i - 1)) || (wide(ys, j) && wide(ys, j - 1)));                // a corner of one of the even ones
    const e = near.length ? _snowEdge(near, x, y, cell + 1.2) : null;
    let close = own && e && e.d < cell * 0.95;
    // Across an edge that runs aslant the next corner in is up to a square's own diagonal from it, and left where it was
    // the bank lay out over the walk (V5.13). Not in a path so narrow that it is as near to the other side.
    if (own && !close && e && e.inside && e.d < cell * 1.45) { const g = cell * 1.45 / e.d, o = _snowEdge(near, x + (x - e.px) * g, y + (y - e.py) * g, 0.01); close = !!(o && o.inside); }
    if (low[k] && !close && !(own && e && e.inside)) high = -L.under;
    else if (e && e.inside) {
      // Under what is shovelled; the last ones close in to the edge, so that it is steep.
      gone[k] = 1; high = -L.under;
      if (close && e.d > 1e-6 && e.d < Infinity) {
        const g = L.steep / e.d, face = (_snowLying(s, e.px, e.py) + L.under) / L.steep;
        downX = (x - e.px) * g * face; downY = (y - e.py) * g * face;             // how far down its face, and which way that is
        x = e.px + (x - e.px) * g; y = e.py + (y - e.py) * g;
      }
    } else {
      if (close) { x = e.px; y = e.py; }
      const d = e ? (close ? 0 : e.d) : 9, out = Math.max(b.min_x - x, x - b.max_x, b.min_y - y, y - b.max_y, 0);
      // What came off the walk lies along it, in shovelfuls; along a wall, under the eaves, it lies thin.
      high = Math.max(0.012, _snowLying(s, x, y) * (e && e.room ? 0.4 + 0.6 * _snowSmooth(d / 0.8) : d < 0.9 ? (close ? 0.92 : 1) + 0.5 * Math.exp(-Math.pow((d - 0.32) / 0.26, 2)) * (0.35 + 1.3 * s.waves[1](x / 11, y / 11)) : 1));
      high = rim ? -L.under : high * (1 - 0.9 * _snowSmooth((out - (L.beyond - L.fade)) / L.fade));
    }
    pos[k * 3] = x; pos[k * 3 + 1] = groundHeightAt(x, y, t) + high; pos[k * 3 + 2] = -y; uv[k * 2] = downX; uv[k * 2 + 1] = downY;
  }
  for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) {
    const a = j * nx + i, c = a + nx;
    if (bare[a] || (gone[a] && gone[a + 1] && gone[c] && gone[c + 1])) continue;
    // Cut along the shorter way across, or a bank running aslant is a saw.
    const far = (p, q) => Math.hypot(pos[p * 3] - pos[q * 3], pos[p * 3 + 1] - pos[q * 3 + 1], pos[p * 3 + 2] - pos[q * 3 + 2]);
    if (far(a, c + 1) < far(a + 1, c)) idx.push(a, a + 1, c + 1, a, c + 1, c); else idx.push(a, a + 1, c, a + 1, c + 1, c);
  }
  yield;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, mat);
  // It hides by its depth and not by its turn, so it is drawn after what stands: none
  // of it is worked out behind a house. Nor is what lies under it drawn at all.
  mesh.name = 'snow'; mesh.receiveShadow = true; mesh.renderOrder = 1;
  _snowBuries(group, b);
  group.add(mesh);
  _snowOnBeds(group, sc, (sc.surfaces || []).filter((q) => !q.level), 'snow');
  if (typeof deckSnow === 'function') _snowOnBeds(group, sc, deckSnow(sc), 'roof');      // (the ground's shade is under it and not on it)
  return mesh;
}

// What was laid on the ground and not shovelled is under it: a lawn, a bed, a pond's ice.
function _snowBuries(group, b) {
  const box = new THREE.Box3(), clear = SNOW_LIES.beyond - SNOW_LIES.fade;
  group.traverse((o) => {
    if (!o.isMesh || !/^(surface:|strip$|shore$|mulch-rings$)/.test(o.name) || o.material.depthWrite || SNOW_SWEPT[o.name.slice(8)]) return;
    o.geometry.computeBoundingBox(); box.copy(o.geometry.boundingBox);
    if (box.min.x > b.min_x - clear && box.max.x < b.max_x + clear && -box.max.z > b.min_y - clear && -box.min.z < b.max_y + clear) o.visible = false;
  });
}

// On a raised bed it is a loaf: over the soil's edge it is rounded down to the frame. `thin`: of a stair's tread, which is trodden.
function _snowOnBeds(group, sc, beds, look) {
  const pos = [], uv = [], idx = [], mat = snowMat(look, { side: THREE.DoubleSide }), t = sc.terrain || null;
  for (const s of beds) {
    if (!(s.lift_m > 0) || !s.ring || s.ring.length < 3 || !mat) continue;
    const d = _snow.deep * 0.9 * (s.thin || 1), at = _waterRing(s.ring), n = at.length, from = pos.length / 3, rows = 6, on = typeof liesOn === 'function' ? liesOn(s) : groundHeightAt; let area = 0, round = 0;
    at.forEach(([x, y], i) => { const q = at[(i + 1) % n]; area += (x * q[1] - q[0] * y) / 2; round += Math.hypot(q[0] - x, q[1] - y); });
    const r = Math.min(0.2, 1.4 * area / round);                                             // and no wider than a narrow one allows
    const put = (x, y, high, nx, ny) => { pos.push(x, on(x, y, t) + s.lift_m + high, -y); uv.push(nx * (d - high), ny * (d - high)); };
    for (let k = 0; k <= rows; k++) {
      const a = k / rows * Math.PI / 2, by = r * (1 - Math.cos(a)) - 0.02;                    // a quarter of a round, foot to top
      for (const [x, y, nx, ny] of at) put(x - nx * by, y - ny * by, k ? d * Math.sin(a) : -0.02, nx, ny);
      if (k < rows) for (let i = 0; i < n; i++) { const a0 = from + k * n + i, a1 = from + k * n + (i + 1) % n; idx.push(a0, a1, a0 + n, a1, a1 + n, a0 + n); }
    }
    const top = from + rows * n;
    for (const tri of THREE.ShapeUtils.triangulateShape(at.map(([x, y, nx, ny]) => new THREE.Vector2(x - nx * (r - 0.02), y - ny * (r - 0.02))), [])) for (const i of tri) idx.push(top + i);
  }
  if (!pos.length) return;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = 'bed-snow'; mesh.receiveShadow = true; mesh.renderOrder = 1;
  group.add(mesh);
}

// On a roof it is a slab with a rounded lip along every edge. `roofs`: the
// geometries of the bare ones, sheets of triangles or boxes (02c-site.js).
function snowOnRoofs(group, roofs) {
  if (!_snow || !roofs.length) return;
  const d = _snow.deep * 0.8, pos = [], nor = [], sides = new Map(), V = [0, 1, 2].map(() => new THREE.Vector3()), n = new THREE.Vector3(), e = new THREE.Vector3();
  const key = (v) => Math.round(v.x * 100) + ',' + Math.round(v.y * 100) + ',' + Math.round(v.z * 100);
  const put = (v, up, ox, oz, nx, ny, nz) => { pos.push(v.x + ox, v.y + up, v.z + oz); nor.push(nx, ny, nz); };
  for (const geo of roofs) {
    const p = geo.attributes.position, idx = geo.index, count = idx ? idx.count : p.count, box = geo.type === 'ExtrudeGeometry';
    for (let i = 0; i < count; i += 3) {
      V.forEach((v, k) => v.fromBufferAttribute(p, idx ? idx.getX(i + k) : i + k));
      n.subVectors(V[1], V[0]).cross(e.subVectors(V[2], V[0])).normalize();
      if (box ? n.y < 0.3 : Math.abs(n.y) < 0.3) continue;                     // its top alone; a sheet may be wound either way
      const [a, b, c] = n.y < 0 ? [V[0], V[2], V[1]] : V; if (n.y < 0) n.negate();
      for (const v of [a, b, c]) put(v, d, 0, 0, n.x, n.y, n.z);
      for (const [q, r, s] of [[a, b, c], [b, c, a], [c, a, b]]) { const k = [key(q), key(r)].sort().join('|'); if (sides.has(k)) sides.set(k, null); else sides.set(k, [q.clone(), r.clone(), s.clone()]); }
    }
  }
  for (const s of sides.values()) {
    if (!s) continue;                                                            // a ridge: both sides of it have snow
    const [q, r, t] = s, l = Math.hypot(r.x - q.x, r.z - q.z) || 1; let ox = (r.z - q.z) / l, oz = -(r.x - q.x) / l;
    if ((t.x - q.x) * ox + (t.z - q.z) * oz > 0) { ox = -ox; oz = -oz; }
    const row = [[d, 0, 0.35, 0.94], [d * 0.62, 0.045, 0.92, 0.38], [-0.02, 0.02, 1, -0.1]];
    for (let k = 0; k < 2; k++) for (const [v, w] of [[q, k], [r, k], [r, k + 1], [q, k], [r, k + 1], [q, k + 1]]) { const [up, out, h, y] = row[w]; put(v, up, ox * out, oz * out, ox * h, y, oz * h); }
  }
  const geo = new THREE.BufferGeometry(), mat = snowMat('roof', { side: THREE.DoubleSide });
  if (!pos.length || !mat) return;
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2));
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = 'roof-snow'; mesh.receiveShadow = true; mesh.renderOrder = 1;
  group.add(mesh);
}

// Its material, kept for the session as the ground's others are: 'snow' the layer's,
// 'field' the open ground's beyond it.
function snowMat(look, opts) {
  const key = 'snow|' + look + (opts ? '|both' : '') + QUALITY;
  const mat = SITE_MATS[key] || groundMaterial(look, false, opts || { side: THREE.FrontSide });
  if (mat) SITE_MATS[key] = mat;                             // (Stylised has none)
  return mat;
}

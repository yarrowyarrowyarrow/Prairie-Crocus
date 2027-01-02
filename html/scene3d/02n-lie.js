// html/scene3d/02n-lie.js — how the ground lies: a dip, a mound, a floor a step up (V5.12, F431).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// A rain garden is "a shallow dip" and a swale "a shallow ditch" in the app's own words,
// and both were a dark patch on a lawn as flat as a table; a rock garden was grey paint.
// Now the ground itself goes down and up: how far, and how wide the sides are, is
// src/scene_kinds.py's to say (`sunk_m`, `mound_m`, `bank_m`: stated estimates, as a
// rock's size is), and this only lays it.
//
//   siteShapeAt(x, y)     metres the ground there is over (or under) the land as surveyed.
//                         groundHeightAt (02-plants.js) adds it, so whatever stands, walks
//                         or lies there goes with it.
//   shapedLines(lines)    the ground's own mesh is cut finer where it bends,
//   shapedSurface(ring)   and so is what is laid there, along the same lines, so that the
//                         one never comes through the other;
//   shapedCells(box, u)   or whole squares of it, for what ends where its own pieces do;
//   softSurface(ring)     the same on ground that is level: grass is not cut with a knife;
//   liesOn(s)             what a surface lies on: a deck goes over a dip, and is not laid
//                         down into it (V5.21, F529).
//
// The yard's own lawn runs on level over a dip, unseen: whatever is seen through its mouth
// is the dip, painted after it. Over a mound the ground itself hides it.

const LIE = { step: [0.12, 0.3], most: 260 };      // m between two lines where it bends, and how many lines there may be each way
let SITE_SHAPES = [], SITE_LINES = null;

// A yard lies the same in every month, and a slider asks for one after another: so where nothing of what lies or stands
// in it but its plants has changed since the last scene, the shapes are that one's, and with them all that was worked out
// of how it lies (`made`, by lieKept). They are the month's own (28i-stands.js), so that no other yard's is ever taken.
let _LIE_KEPT = { key: '', shapes: [] };
function setSiteShapes(sc) {
  const s = sc || {}, key = JSON.stringify([s.bounds, s.ground, s.street, s.surfaces, s.lines, s.buildings, s.structures, s.mulch_rings, s.terrain]);
  if (key !== _LIE_KEPT.key) _LIE_KEPT = { key, shapes: _lieShapes(s.surfaces || [], (s.lines || []).filter((l) => l.kind === 'strip' && l.sunk_m > 0 && (l.points || []).length > 1)) };
  SITE_SHAPES = _LIE_KEPT.shapes;
}
// `make()`, or what it gave for another month under the same name, which says all that it goes by but the yard. A
// geometry is given out as a copy: a month that goes frees its own, and a join or a street's run writes into it.
function lieKept(name, make) {
  const made = SITE_SHAPES.made; if (!made) return make();
  if (!made.has(name)) made.set(name, make());
  const of = made.get(name);
  return of && of.isBufferGeometry ? of.clone() : of;
}
function _lieShapes(lies, runs) {
  const shapes = [], add = (pts, up, bank, more) => {
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]), out = more.half || 0;
    shapes.push(Object.assign({ up, bank: Math.max(0.05, bank || 0.5), x0: Math.min(...xs) - out, x1: Math.max(...xs) + out, y0: Math.min(...ys) - out, y1: Math.max(...ys) + out, cut: [] }, more));
  };
  // What is laid is laid level: a path across a bed goes through its heap and not over it, and a frame or a pool in
  // one stands on the ground the heap is on.
  const flat = lies.filter((s) => s.ring && s.ring.length > 2 && !s.mound_m && (s.lift_m > 0 || s.shore_m > 0 || (SURFACE_LOOK[s.kind] || {}).hard)).map((s) => ({ ring: s.ring, box: _tuftBox(s.ring, 0) }));
  for (const s of lies) {
    const up = (s.mound_m || 0) - (s.sunk_m || 0);
    if (!up || !s.ring || s.ring.length < 3) continue;
    const b = _tuftBox(s.ring, 0);
    add(s.ring, up, s.bank_m, { ring: s.ring, cut: up > 0 ? flat.filter((f) => f.ring !== s.ring && f.box[0] < b[2] && f.box[2] > b[0] && f.box[1] < b[3] && f.box[3] > b[1]) : [] });
  }
  for (const s of runs) add(s.points, -s.sunk_m, s.bank_m, { line: s.points, half: (s.width_m || 1.5) / 2 });
  shapes.metres = new Map(); shapes.made = new Map();
  return shapes;
}

// From a place to a stretch of a line, `[ax, ay, bx, by]`, and to the nearest of a line's; `round`: and back to its first point.
function _lieTo(x, y, ax, ay, bx, by) {
  const ex = bx - ax, ey = by - ay, t = Math.min(1, Math.max(0, ((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey || 1)));
  return Math.hypot(x - ax - ex * t, y - ay - ey * t);
}
function _lieOff(pts, x, y, round) {
  let best = Infinity;
  for (let i = round ? 0 : 1, j = round ? pts.length - 1 : 0; i < pts.length; j = i++) best = Math.min(best, _lieTo(x, y, pts[j][0], pts[j][1], pts[i][0], pts[i][1]));
  return best;
}

// Every point of the ground's mesh asks how it lies, five times over, and a park has a hundred heaps with eighty paths
// through them: 4 s of a month's setting-down. So it is worked out once for each metre of the yard which shapes there
// are, and of each outline which stretches can say anything there: those that could be the nearest to some place of it
// (`near`), and those a line due east from one could cross (`east`, for whether it is inside; none where all of the
// metre is on one side). What is asked is asked of those, so the answer is the same (tests/test_yard_lies.py).
function _lieStretches(pts, round, i, j) {
  const all = [], cx = i + 0.5, cy = j + 0.5, r = 0.7072; let least = Infinity;
  for (let q = round ? 0 : 1, p = round ? pts.length - 1 : 0; q < pts.length; p = q++) { const e = [pts[p][0], pts[p][1], pts[q][0], pts[q][1]], off = _lieTo(cx, cy, ...e); all.push([off, e]); least = Math.min(least, off); }
  const near = all.filter(([off]) => off <= least + 2 * r).map(([, e]) => e), at = { near, from: least - r, to: least + r, east: null, inside: !!round && _inRing(cx, cy, pts) };
  if (round && least <= r) at.east = all.map(([, e]) => e).filter(([ax, ay, bx, by]) => Math.max(ax, bx) > i - 1e-6 && Math.max(ay, by) >= j - 1e-6 && Math.min(ay, by) <= j + 1 + 1e-6);
  return at;
}
function _lieInside(at, x, y) {
  if (!at.east) return at.inside;
  let hit = false;
  for (const [xj, yj, xi, yi] of at.east) if ((yi > y) !== (yj > y) && x < xi + (y - yi) * (xj - xi) / (yj - yi)) hit = !hit;
  return hit;
}
const _lieNear = (at, x, y) => { let best = Infinity; for (const e of at.near) best = Math.min(best, _lieTo(x, y, e[0], e[1], e[2], e[3])); return best; };
function _lieMetre(i, j) {
  const out = [];
  for (const s of SITE_SHAPES) {
    if (i + 1 < s.x0 || i > s.x1 || j + 1 < s.y0 || j > s.y1) continue;
    const own = _lieStretches(s.line || s.ring, !s.line, i, j);
    if (s.line ? own.from >= s.half : !own.east && !own.inside) continue;
    const cuts = s.cut.map((c) => _lieStretches(c.ring, true, i, j)).filter((c) => c.east || c.inside || c.from < s.bank);
    if (cuts.some((c) => !c.east && c.inside)) continue;                  // (all of it is laid)
    out.push({ s, own, cuts, all: !cuts.length && (s.line ? s.half - own.to >= s.bank : !own.east && own.from >= s.bank) });
  }
  return out;
}
// How far in from its edge a place is, for one of those; not over 0 outside it.
function _lieIn(at, x, y) {
  if (at.s.line) return at.s.half - _lieNear(at.own, x, y);
  let d = _lieInside(at.own, x, y) ? _lieNear(at.own, x, y) : 0;
  for (const c of at.cuts) if (d > 0) d = _lieInside(c, x, y) ? 0 : Math.min(d, _lieNear(c, x, y));
  return d;
}
function siteShapeAt(x, y) {
  const i = Math.floor(x), j = Math.floor(y), key = i * 65536 + j, metres = SITE_SHAPES.metres; let of = metres.get(key), down = 0, up = 0;
  if (!of) metres.set(key, of = _lieMetre(i, j));
  for (const at of of) {
    const d = at.all ? at.s.bank : _lieIn(at, x, y);
    if (!(d > 0)) continue;
    const t = Math.min(1, d / at.s.bank), z = at.s.up * t * t * (3 - 2 * t);
    if (z < 0) down = Math.min(down, z); else up = Math.max(up, z);
  }
  return down + up;
}

// A mesh's lines along one axis, with more of them across each dip and mound.
function shapedLines(lines, axis) {
  if (!SITE_SHAPES.length) return lines;
  const a = axis + '0', b = axis + '1', each = (s) => Math.min(LIE.step[1], Math.max(LIE.step[0], s.bank / 4));
  const wider = Math.max(1, SITE_SHAPES.reduce((n, s) => n + (s[b] - s[a]) / each(s), 0) / LIE.most), out = lines.slice();
  for (const s of SITE_SHAPES) { const n = Math.ceil((s[b] - s[a]) / (each(s) * wider)); for (let i = 0; i <= n; i++) out.push(s[a] + (s[b] - s[a]) * i / n); }
  out.sort((p, q) => p - q);
  const own = new Set(lines), kept = [];
  for (const v of out) {
    if (v === kept[kept.length - 1]) continue;
    // Two side by side are one: the ground's own where it is one of them.
    if (kept.length && v - kept[kept.length - 1] < 0.045) { if (own.has(v) && !own.has(kept[kept.length - 1])) kept[kept.length - 1] = v; else if (own.has(v)) kept.push(v); } else kept.push(v);
  }
  return kept;
}

// What of an outline lies where `side(p)`, which is straight, is not under 0.
function _lieHalf(pts, side) {
  const out = [];
  pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length], a = side(p), b = side(q); if (a >= 0) out.push(p); if ((a > 0 && b < 0) || (a < 0 && b > 0)) { const t = a / (a - b); out.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); } });
  return out.filter((p, k) => { const q = out[(k + 1) % out.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-4; });
}

// Whether a surface lies over any of them.
function shapesUnder(ring) {
  if (!SITE_SHAPES.length || !SITE_LINES || !ring || ring.length < 3) return false;
  const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  return SITE_SHAPES.some((s) => s.x0 < x1 && s.x1 > x0 && s.y0 < y1 && s.y1 > y0);
}

// A ring as a mesh cut along the ground's own lines, `lift` over it. `uvAt(x, y)`: what goes
// with each corner where that is not its place on the picture. `land`: on the land as surveyed,
// over whatever was dug in it or heaped on it. It lies on the ground's own flat halves wherever
// it is, so nothing of the ground ever stands through it: with triangles of its own, 13% of a real
// yard's lawn was under the grass round it (V5.13, F461).
function shapedSurface(ring, terrain, lift, tile, uvAt, land) {
  const { xs, ys } = SITE_LINES, rx = ring.map((p) => p[0]), ry = ring.map((p) => p[1]), pos = [], nor = [], uv = [], idx = [], seen = new Map(), e = 0.05;
  const from = (all, lo) => { let i = 0; while (i + 2 < all.length && all[i + 1] <= lo) i++; return i; }, h = (x, y) => (land ? landHeightAt : groundHeightAt)(x, y, terrain);
  const put = (x, y, z) => {
    const key = Math.round(x * 5e3) + ',' + Math.round(y * 5e3); let i = seen.get(key);
    if (i === undefined) {
      i = pos.length / 3; seen.set(key, i);
      const nx = (h(x - e, y) - h(x + e, y)) / (2 * e), ny = (h(x, y + e) - h(x, y - e)) / (2 * e), l = Math.hypot(nx, 1, ny), at = uvAt ? uvAt(x, y) : [x / tile, y / tile];
      pos.push(x, (z === undefined ? h(x, y) : z) + lift, -y); nor.push(nx / l, 1 / l, ny / l); uv.push(at[0], at[1]);
    }
    return i;
  };
  // What of the outline lies on one side of a line; the parts of a square cut by it are its corners in turn.
  const cut = (pts, k, at, over) => {
    const out = [], in_ = (p) => (over ? p[k] >= at : p[k] <= at);
    pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length], a = in_(p), b = in_(q); if (a) out.push(p); if (a !== b) { const t = (at - p[k]) / (q[k] - p[k]), r = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]; r[k] = at; out.push(r); } });
    return out;
  };
  const i1 = Math.max(...rx), j1 = Math.max(...ry);
  for (let j = from(ys, Math.min(...ry)); j + 1 < ys.length && ys[j] < j1; j++) {
    const row = cut(cut(ring, 1, ys[j], true), 1, ys[j + 1], false);
    if (row.length < 3) continue;
    for (let i = from(xs, Math.min(...rx)); i + 1 < xs.length && xs[i] < i1; i++) {
      const piece = cut(cut(row, 0, xs[i], true), 0, xs[i + 1], false).filter((p, k, all) => { const q = all[(k + 1) % all.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-4; });
      if (piece.length < 3) continue;
      const area = piece.reduce((s, p, k) => { const q = piece[(k + 1) % piece.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2, whole = (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j]);
      if (Math.abs(area) < 1e-6) continue;
      if (Math.abs(area) > 0.9999 * whole) {
        // Along the same way across as the ground's (THREE.PlaneGeometry), or one stands over the other between two lines.
        const a = put(xs[i], ys[j + 1]), b = put(xs[i], ys[j]), c = put(xs[i + 1], ys[j]), d = put(xs[i + 1], ys[j + 1]);
        idx.push(a, b, d, b, c, d);
      } else {
        // Part of a square: on the square's two halves, and cut where they meet wherever that is a crease.
        const x0 = xs[i], y0 = ys[j], w = xs[i + 1] - x0, d = ys[j + 1] - y0, h0 = h(x0, y0), hx = h(xs[i + 1], y0), hy = h(x0, ys[j + 1]), h1 = h(xs[i + 1], ys[j + 1]);
        const over = (p) => (p[0] - x0) / w - (p[1] - y0) / d, on = ([x, y]) => { const u = (x - x0) / w, v = (y - y0) / d; return h0 + (u > v ? u * (hx - h0) + v * (h1 - hx) : v * (hy - h0) + u * (h1 - hy)); };
        for (const part of Math.abs(h0 + h1 - hx - hy) < 0.002 ? [piece] : [_lieHalf(piece, over), _lieHalf(piece, (p) => -over(p))]) {
          if (part.length < 3) continue;
          const own = part.map((p) => put(p[0], p[1], on(p)));
          for (const t of THREE.ShapeUtils.triangulateShape(part.map((p) => new THREE.Vector2(p[0], p[1])), [])) {
            const [p, q, r] = t.map((k) => part[k]), turn = (q[0] - p[0]) * (r[1] - p[1]) - (r[0] - p[0]) * (q[1] - p[1]);
            if (Math.abs(turn) > 1e-9) idx.push(own[t[0]], own[t[turn > 0 ? 1 : 2]], own[t[turn > 0 ? 2 : 1]]);
          }
        }
      }
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  return geo;
}

// Squares of the ground's own, wherever `uAt(x, y)` is under 1.1: 0 within, and from there to 1
// only what stands highest of the stuff is left (GD_SHORE, 02h-groundlook.js). `box`: [x0, y0, x1, y1].
function shapedCells(box, terrain, lift, uAt) {
  const { xs, ys } = SITE_LINES, pos = [], nor = [], uv = [], idx = [], seen = new Map(), e = 0.05, h = (x, y) => groundHeightAt(x, y, terrain);
  const at = (i, j) => {
    const key = i * 4096 + j; let v = seen.get(key);
    if (v === undefined) {
      const x = xs[i], y = ys[j], nx = (h(x - e, y) - h(x + e, y)) / (2 * e), ny = (h(x, y + e) - h(x, y - e)) / (2 * e), l = Math.hypot(nx, 1, ny);
      v = pos.length / 3; seen.set(key, v); pos.push(x, h(x, y) + lift, -y); nor.push(nx / l, 1 / l, ny / l); uv.push(uAt(x, y), 0);
    }
    return v;
  };
  for (let i = 0; i + 1 < xs.length; i++) if (xs[i + 1] > box[0] && xs[i] < box[2]) for (let j = 0; j + 1 < ys.length; j++) if (ys[j + 1] > box[1] && ys[j] < box[3]) {
    const mx = (xs[i] + xs[i + 1]) / 2, my = (ys[j] + ys[j + 1]) / 2;
    if (Math.min(uAt(mx, my), uAt(xs[i], ys[j]), uAt(xs[i + 1], ys[j]), uAt(xs[i], ys[j + 1]), uAt(xs[i + 1], ys[j + 1])) > 1.1) continue;
    const a = at(i, j + 1), b = at(i, j), c = at(i + 1, j), d = at(i + 1, j + 1);
    idx.push(a, b, d, b, c, d);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  return geo;
}

// What lies over a whole yard (its fallen leaves), on the ground's own squares as far as `box`: down a dip and over a heap
// with it. It is where the ground is, 2 cm under what is laid (02-plants.js). Null where the ground is level.
function shapedOver(box) {
  const of = SITE_SHAPES.length && SITE_LINES && SITE_SHAPES.made && SITE_SHAPES.made.get('ground'); if (!of) return null;
  const { xs, ys } = SITE_LINES, w = xs.length, h = ys.length, idx = [], geo = new THREE.BufferGeometry();
  for (let r = 0; r + 1 < h; r++) if (ys[h - 1 - r] > box[1] && ys[h - 2 - r] < box[3]) for (let c = 0; c + 1 < w; c++) if (xs[c + 1] > box[0] && xs[c] < box[2]) { const a = r * w + c, b = a + w; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  for (const k of ['position', 'normal', 'uv']) geo.setAttribute(k, of.attributes[k]);
  geo.setIndex(idx);
  return geo;
}

// A drawn area whose edge is its own stuff, `soft` metres of it, a third outside the line it was drawn with. Grass that
// is let grow has more (`soft` in its row of GROUND_LOOK): it thins out into what lies round it and has no line at all.
const LIE_SOFT = 0.26;
function softSurface(ring, terrain, lift, tile, wide) {
  const soft = wide || LIE_SOFT, xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]);
  if (shapesUnder(ring)) return shapedCells([Math.min(...xs) - soft, Math.min(...ys) - soft, Math.max(...xs) + soft, Math.max(...ys) + soft], terrain, lift, (x, y) => Math.max(0, 0.66 - (_inRing(x, y, ring) ? 1 : -1) * _lieOff(ring, x, y, true) / soft));
  const at = _waterRing(ring), n = at.length, out = [], in_ = [];
  for (const [x, y, nx, ny] of at) {
    out.push([x + nx * soft * 0.34, y + ny * soft * 0.34]);
    // In as far as there is room for: a narrow place, a corner.
    let q = [x, y]; for (const k of [1, 0.7, 0.45, 0.25]) { const d = soft * 0.66 * k, p = [x - nx * d, y - ny * d]; if (_inRing(p[0], p[1], ring) && _lieOff(ring, p[0], p[1], true) > 0.8 * d) { q = p; break; } }
    in_.push(q);
  }
  const mid = drapedShape(in_, terrain, lift, tile); mid.attributes.uv.array.fill(0);
  const pos = [], uv = [], idx = [];
  for (let i = 0; i <= n; i++) { for (const [q, u] of [[in_[i % n], 0], [out[i % n], 1]]) { pos.push(q[0], groundHeightAt(q[0], q[1], terrain) + lift, -q[1]); uv.push(u, 0); } if (i < n) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2); }
  const band = new THREE.BufferGeometry();
  band.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); band.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  band.setIndex(idx); band.computeVertexNormals();
  const geo = mergeGeometries([mid, band], false); mid.dispose(); band.dispose();
  return geo;
}

// ── a swale, and what lies in a dip ─────────────────────────────────────────

// Painted at `rank`, as what `kind` is drawn with.
function _lieMesh(group, geo, kind, month, rank, name) {
  const mesh = new THREE.Mesh(geo, siteMat(kind, month)); mesh.name = name; mesh.receiveShadow = true;
  mesh.renderOrder = SITE_ORDER + rank + Math.min(0.4, group.children.length * 1e-3); group.add(mesh);
  return mesh;
}
// How the stones' edge wanders, a hand's breadth in and out: from the place, so it stays where it is.
const _lieWaver = (x, y) => 0.5 * Math.sin(x * 2.9 + 1.7 * Math.sin(y * 1.3)) + 0.5 * Math.sin(y * 3.7 + 1.1 * Math.sin(x * 2.1) + 2.0);
// A swale's banks are whatever it is dug in: a bed, a meadow and a rain garden go down it and up again by themselves
// (shapedSurface, softSurface), and only the yard's own lawn, which runs on level over every dip, is painted again on
// them, straight after itself (until V5.21 they were lawn wherever it ran, and in a bed that was a mown strip). Along
// its bottom, where the water runs, lie its stones. False where that cannot be drawn.
function buildSwale(group, ln, terrain, month, sc) {
  const pts = ln.points || [], half = (ln.width_m || 1.5) / 2, stones = siteMat('river', month), soft = stones.defines && stones.defines.GD_SHORE;
  if (!SITE_LINES || !(ln.sunk_m > 0) || pts.length < 2 || !soft) return false;
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]), box = [Math.min(...xs) - half, Math.min(...ys) - half, Math.max(...xs) + half, Math.max(...ys) + half], up = (rank) => _SITE_LIFT_M * (rank + 1);
  const as = JSON.stringify(ln), lies = (sc && sc.surfaces) || [], lawn = lies.find((s) => s.base && s.ring), run = streamOf(ln, lies);
  if (lawn) {
    const mesh = _lieMesh(group, lieKept('swale|' + as, () => shapedCells(box, terrain, up(1), (x, y) => (_inRing(x, y, lawn.ring) ? _lieOff(pts, x, y, false) / half : 9))), 'lawn', month, 1, 'strip');
    if (group.userData.lawn !== undefined) mesh.renderOrder = group.userData.lawn + 5e-4;
  }
  const by = run.wide * 1.5; box[0] -= by; box[1] -= by; box[2] += by; box[3] += by;      // (its last stones are spread)
  _lieMesh(group, lieKept('stream|' + as, () => shapedCells(box, terrain, up(4), (x, y) => { if (siteWaterOf(x, y)) return 9; const d = run.off(x, y) / (1.12 + 0.26 * _lieWaver(x, y)); return d < 0.45 ? 0 : (d - 0.45) / 0.55; })), 'river', month, 4.45, 'floor');
  return true;
}
// Where its stones lie: `off(x, y)` is 0 on the line it runs along and 1 at their edge, `wide` from it. Where it ends in a
// rain garden they are spread out, so that what comes in does not wash the soil away.
const STREAM_END = 1.9;
function streamOf(ln, lies) {
  const pts = ln.points || [], wide = (ln.floor_m || 0.4 * (ln.width_m || 1.5)) / 2;
  const ends = [pts[0], pts[pts.length - 1]].filter(([x, y]) => (lies || []).some((s) => s.sunk_m > 0 && s.ring && s.ring.length > 2 && _inRing(x, y, s.ring)));
  return { wide, ends, off: (x, y) => ends.reduce((d, [a, b]) => Math.min(d, Math.hypot(x - a, y - b) / (wide * STREAM_END)), _lieOff(pts, x, y, false) / wide) };
}
// (x, y) -> whether the stones of any of the yard's swales lie there: nothing is mown or grows thick on them.
function onStreams(sc) {
  const all = ((sc && sc.lines) || []).filter((l) => l.kind === 'strip' && l.look === 'swale' && l.sunk_m > 0 && (l.points || []).length > 1).map((l) => ({ run: streamOf(l, sc.surfaces), pts: l.points }));
  if (!all.length) return null;
  const near = byMetre(all, ({ run, pts }) => { const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]), r = run.wide * STREAM_END; return [Math.min(...xs) - r, Math.min(...ys) - r, Math.max(...xs) + r, Math.max(...ys) + r]; });
  return (x, y) => near(x, y).some(({ run }) => run.off(x, y) < 1.0 + 0.14 * _lieWaver(x, y));
}
// A rain garden's floor: the damp of it, in from its sides, in no line anybody drew.
function buildDamp(group, s, terrain, month) {
  const mat = siteMat('rain_floor', month);
  if (!SITE_LINES || !(s.sunk_m > 0) || !(mat.defines && mat.defines.GD_SHORE)) return false;
  const xs = s.ring.map((p) => p[0]), ys = s.ring.map((p) => p[1]), from = (s.bank_m || 0.5) * 0.5, over = Math.max(0.2, (s.bank_m || 0.5) * 0.6);
  _lieMesh(group, lieKept('damp|' + JSON.stringify(s.ring), () => shapedCells([Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)], terrain, _SITE_LIFT_M * (SURFACE_LOOK.rain_floor.rank + 1),
    (x, y) => (_inRing(x, y, s.ring) ? Math.max(0, 1 - (_lieOff(s.ring, x, y, true) * (1 + 0.16 * _lieWaver(x, y)) - from) / over) : 9))), 'rain_floor', month, SURFACE_LOOK.rain_floor.rank, 'floor');
  return true;
}

// Stones along an edge, big ones among small, as they are set to hold it: `[x, y, r]` each, the same
// every time. `side`: how far from the line each may lie, [least, most]; `sizes`: [least, most].
function _lieStones(pts, side, sizes, step, most) {
  const total = pts.slice(1).reduce((l, p, i) => l + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0), rng = mulberry32((Math.round(pts[0][0] * 100) * 7919) ^ Math.round(pts[0][1] * 100) ^ Math.round(side[1] * 1000)), out = [];
  const each = Math.max(step, total / (most || 70)); let next = each * rng();
  for (let i = 0, run = 0; i + 1 < pts.length; i++) {
    const [ax, ay] = pts[i], [bx, by] = pts[i + 1], l = Math.hypot(bx - ax, by - ay) || 1e-6, ux = (bx - ax) / l, uy = (by - ay) / l;
    while (next < run + l) {
      const t = next - run, off = side[0] + (side[1] - side[0]) * rng(), r = sizes[0] + (sizes[1] - sizes[0]) * Math.pow(rng(), 2.2);
      out.push([ax + ux * t - uy * off, ay + uy * t + ux * off, r]);
      next += Math.max(each * (0.35 + 1.3 * rng()), r * 1.6);
    }
    run += l;
  }
  return out;
}
// A closed line as it is, or what of it lies within `near` ([x, y, metres]): a stream's stones are counted out where somebody walks,
// and not over a quarter of a kilometre of it (V5.14).
function _lieRuns(way, near) {
  const shut = way.concat([way[0]]), out = [[]]; if (!near) return [shut];
  for (const p of shut) if (Math.hypot(p[0] - near[0], p[1] - near[1]) < near[2]) out[out.length - 1].push(p); else if (out[out.length - 1].length) out.push([]);
  return out.filter((run) => run.length > 1);
}
// A swale's boulders, as they are set (V5.21): in twos and threes at the foot of its banks, a big one with lesser ones
// against it, now on this side and now on that, and one on either hand where it goes in or out of a rain garden. None on
// a path or under a deck, nor on a plant. `[x, y, r]` each, the biggest by how wide it is.
function _lieBoulders(sc, ln, run, free) {
  const pts = ln.points, width = ln.width_m || 1.5, most = Math.min(0.34, 0.14 * width), rng = mulberry32((Math.round(pts[0][0] * 100) * 7919) ^ Math.round(pts[0][1] * 100) ^ 0xb01d), out = [];
  const put = (x, y, r) => { if (r >= 0.07 && free(x, y, r) && out.every((o) => Math.hypot(o[0] - x, o[1] - y) > 0.72 * (o[2] + r))) { out.push([x, y, r]); return true; } return false; };
  const group = (x, y, ux, uy, side, r) => {            // (ux, uy): the way it runs there; `side` 1: on its left
    const off = run.wide * 0.98 + r * 0.55, bx = x - uy * off * side, by = y + ux * off * side;
    if (!put(bx, by, r)) return;
    for (let k = Math.floor(rng() * 2.6); k--;) { const s = r * (0.36 + 0.34 * rng()), a = (rng() - 0.5) * 2.4 + (rng() < 0.5 ? 0 : Math.PI), d = (r + s) * 0.86, ax = Math.cos(a), ay = 0.45 * Math.sin(a); put(bx + d * (ux * ax - uy * ay), by + d * (uy * ax + ux * ay), s); }
  };
  // Where it passes a rain garden's edge.
  const wet = (sc.surfaces || []).filter((s) => s.sunk_m > 0 && s.ring && s.ring.length > 2);
  let left = 0.5 + 0.8 * rng(), side = rng() < 0.5 ? 1 : -1;
  for (let i = 0; i + 1 < pts.length; i++) {
    const [ax, ay] = pts[i], dx = pts[i + 1][0] - ax, dy = pts[i + 1][1] - ay, l = Math.hypot(dx, dy) || 1e-6, ux = dx / l, uy = dy / l, steps = Math.max(1, Math.ceil(l / 0.1));
    for (const s of wet) for (let k = 0; k < steps; k++) {
      const t0 = k / steps, t1 = (k + 1) / steps; if (_inRing(ax + dx * t0, ay + dy * t0, s.ring) === _inRing(ax + dx * t1, ay + dy * t1, s.ring)) continue;
      for (const hand of [1, -1]) group(ax + dx * t1, ay + dy * t1, ux, uy, hand, most * (0.8 + 0.2 * rng()));
    }
    for (; left < l; left += (0.75 + 1.15 * rng()) * Math.max(0.9, width * 0.62)) { if (rng() < 0.72) side = -side; group(ax + ux * left, ay + uy * left, ux, uy, side, most * (0.46 + 0.54 * Math.pow(rng(), 0.8))); }
    left -= l;
  }
  return out;
}
// What lies along a swale's stream of stones and round a pond (02d-kinds.js lays them with a rock garden's).
function edgeStones(sc) {
  const out = [], b = sc.bounds, near = b && !/^(quiet_lawn)?$/.test(openGround(sc) || '') ? [(b.min_x + b.max_x) / 2, (b.min_y + b.max_y) / 2, 32] : null;
  const dug = (sc.lines || []).filter((ln) => ln.kind === 'strip' && ln.look === 'swale' && ln.sunk_m > 0 && (ln.points || []).length > 1);
  if (dug.length) {
    // A path laid through it is walked on, and a deck over it has room for a hand's breadth of stone.
    const over = byMetre((sc.surfaces || []).filter((s) => s.ring && s.ring.length > 2 && ((SURFACE_LOOK[s.kind] || {}).hard || s.lift_m > 0 || s.kind === 'water')), (s) => _tuftBox(s.ring, 0.4)), hard = (x, y, room) => over(x, y).some((s) => (room < 0.12 && s.edge === 'boards' ? false : _inRing(x, y, s.ring) || (room >= 0.12 && _lieOff(s.ring, x, y, true) < room)));
    const plants = byMetre((sc.plants || []).filter(standing), (p) => [p.x - 0.5, p.y - 0.5, p.x + 0.5, p.y + 0.5]), free = (x, y, r) => !hard(x, y, Math.max(0.12, r)) && !plants(x, y).some((p) => Math.hypot(p.x - x, p.y - y) < r + 0.07);
    for (const ln of dug) {
      const run = streamOf(ln, sc.surfaces), w = run.wide, small = [], big = _lieBoulders(sc, ln, run, free);
      for (const s of [1, -1]) small.push(..._lieStones(ln.points, s > 0 ? [0.72 * w, 1.16 * w] : [-0.72 * w, -1.16 * w], [0.035, 0.125], 0.26));
      // And over all its bed the smaller ones, as they were tipped in: five lanes, each past the next.
      for (let q = -2; q <= 2; q++) small.push(..._lieStones(ln.points, [(q - 0.8) * 0.42 * w, (q + 0.8) * 0.42 * w], [0.026, 0.072], 0.085, 100));
      // Spread where it ends in a rain garden.
      for (const [x, y] of run.ends) { const rng = mulberry32((Math.round(x * 100) * 7919) ^ Math.round(y * 100) ^ 0xe4d), R = w * STREAM_END; for (let k = Math.round(26 * R * R / 0.5); k-- > 0;) { const a = rng() * 6.283, d = R * Math.sqrt(rng()); small.push([x + d * Math.cos(a), y + d * Math.sin(a), 0.03 + 0.085 * Math.pow(rng(), 2)]); } }
      out.push(...big, ...small.filter(([x, y, r]) => !hard(x, y, 0) && !big.some((o) => Math.hypot(o[0] - x, o[1] - y) < 0.8 * o[2])));
    }
  }
  for (const s of sc.surfaces || []) if (s.shore_m && s.ring && s.ring.length > 2 && !buried(sc, s)) {
    const area = s.ring.reduce((a, p, i) => { const q = s.ring[(i + 1) % s.ring.length]; return a + p[0] * q[1] - q[0] * p[1]; }, 0), way = area > 0 ? s.ring : s.ring.slice().reverse();
    // The biggest of them as the pond is: round a tub's worth of water a stone 40 cm across was the whole of it.
    const most = Math.min(0.19, 0.075 * Math.sqrt(Math.abs(area) / 2) + 0.02);
    for (const run of _lieRuns(way, near)) out.push(..._lieStones(run, [-0.4 * s.shore_m, 0.22 * s.shore_m], [Math.min(0.05, 0.5 * most), most], 0.1 + 1.26 * most));
    // The smaller ones among them, out over the grass and down to the water.
    const small = [Math.min(0.02, 0.3 * most), Math.min(0.062, 0.55 * most)];
    for (const [a, b] of [[-0.62, -0.2], [-0.35, 0.1], [-0.05, 0.36], [0.2, 0.56]]) for (const run of _lieRuns(way, near)) out.push(..._lieStones(run, [a * s.shore_m, b * s.shore_m], small, 0.075 + small[1] * 0.4, near ? 260 : 110));
  }
  return out;
}

// ── round a fire ────────────────────────────────────────────────────────────

// Grass does not stand the heat of a steel ring, nor the feet round one: baked, sooty soil at the steel and dead grass a
// hand's breadth past it, in no line, and only where what the ring stands on is a lawn. It goes with the thing, as the
// shade under it does.
SURFACE_LOOK.scorch = { rank: 4, tile: 1.4, base: '#4b463f', soft: true };
SURFACE_LOOK.dead_grass = { rank: 3, tile: 3.2, base: '#9b8a5c', soft: true };
const _SCORCH = { dead_grass: [0.84, 0.08], scorch: [0.66, 0.05] };       // how far out each is, of a ring a metre across, and how far that wavers
function firesOnLawn(sc) {
  const lies = _gdLies(sc);
  return (sc.structures || []).filter((s) => s.struct_id === 'fire_pit' && s.x != null && _gdTopAt(lies, s.x, s.y) === 'lawn').map((s) => [s.x, s.y, (s.size_m || 2) / 2]);
}
function buildScorch(group, sc) {
  if (typeof QUALITY === 'undefined' || QUALITY === 0 || seasonSnow(sc.month)) return;
  for (const [x, y, k] of firesOnLawn(sc)) for (const kind in _SCORCH) {
    const [far, waver] = _SCORCH[kind], ring = [];
    for (let i = 0; i < 40; i++) { const a = i / 40 * 2 * Math.PI, r = k * (far + waver * (0.6 * Math.sin(a * 3 + x) + 0.5 * Math.sin(a * 5 + y * 2) + 0.4 * Math.sin(a * 8 + x + y))); ring.push([x + r * Math.cos(a), y + r * Math.sin(a)]); }
    _surfaceMesh(group, ring, kind, siteMat(kind, sc.month), sc.terrain || null, 'scorch');
  }
}

// ── a deck's boards at its edge ─────────────────────────────────────────────

// What a surface lies on, as (x, y, terrain) -> metres: the ground as it lies, but a deck goes over whatever was dug under
// it (V5.21, F529: laid with the ground, one across a swale sagged into it), and one that is a swale's footbridge
// (`spans`, src/scene_kinds.py) is straight from end to end, as the beams under it are. One that stands at a height is
// level (`level`, V5.42, 02ya-deck.js): its floor is as far over this as it is high.
function liesOn(s) {
  if (!s || s.edge !== 'boards') return groundHeightAt;
  if (s.level) { let of = 0, z = s.at; const on = (x, y, t) => { if (s.at === undefined && of !== t) { of = t; z = deckLevel(s, t) - s.lift_m; } return z; }; on.level = true; return on; }
  if (!s.spans) return landHeightAt;
  const n = s.ring.length, mx = s.ring.reduce((a, p) => a + p[0], 0) / n, my = s.ring.reduce((a, p) => a + p[1], 0) / n; let of = 0, z = null;
  const on = (x, y, t) => {
    if (!z || of !== t) {                                                     // the level nearest its corners
      let xx = 0, xy = 0, yy = 0, xz = 0, yz = 0, m = 0; of = t;
      for (const [a, b] of s.ring) m += landHeightAt(a, b, t) / n;
      for (const [a, b] of s.ring) { const h = landHeightAt(a, b, t) - m; xx += (a - mx) * (a - mx); xy += (a - mx) * (b - my); yy += (b - my) * (b - my); xz += (a - mx) * h; yz += (b - my) * h; }
      const d = xx * yy - xy * xy || 1; z = [m, (xz * yy - yz * xy) / d, (yz * xx - xz * xy) / d];
    }
    return z[0] + z[1] * (x - mx) + z[2] * (y - my);
  };
  on.spans = s.spans;
  return on;
}
// A floor's own sheet, `lift` over what it lies on. On level ground it is flat; on a slope a deck is cut along the ground's lines.
// The boards in a deck's picture run north; a footbridge's lie along the water, for one walks across them.
function floorOver(ring, on, terrain, lift, tile) {
  if (terrain && on === landHeightAt) return drapedShape(ring, terrain, lift, tile);
  const geo = drapedShape(ring, null, lift, tile), pos = geo.attributes.position, uv = geo.attributes.uv;
  if (on.spans) for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), y = -pos.getZ(i), [ux, uy] = on.spans; uv.setXY(i, (x * uy - y * ux) / tile, (x * ux + y * uy) / tile); }
  if (terrain) { for (let i = 0; i < pos.count; i++) pos.setY(i, pos.getY(i) + on(pos.getX(i), -pos.getZ(i), terrain)); geo.computeVertexNormals(); }
  return geo;
}
// A footbridge over a swale (V5.21): beams from bank to bank under its boards, seen from the side with the stones going on
// beneath them, and along each side of it a timber on blocks, that a wheel or a foot does not run off.
const BRIDGE = { board: 0.028, beam: [0.07, 0.19], each: 0.75, kerb: 0.088, block: [0.03, 0.2, 1.2] };
function bridgeEdge(s, terrain, snow) {
  const mat = typeof uprightMat === 'function' ? uprightMat('boards', 'boards', UP_WOOD.deck, snow) : null, on = liesOn(s), out = [], [ux, uy, deep] = s.spans, vx = -uy, vy = ux;
  const top = s.lift_m + _SITE_LIFT_M * (SURFACE_LOOK.deck.rank + 1), ring = s.ring, us = ring.map(([x, y]) => x * ux + y * uy), lo = Math.min(...us), hi = Math.max(...us);
  // From bank to bank at `u` across it, whatever its outline: [from, to] along (vx, vy).
  const reach = (u) => { const at = []; ring.forEach(([ax, ay], i) => { const [bx, by] = ring[(i + 1) % ring.length], a = ax * ux + ay * uy, b = bx * ux + by * uy; if ((a > u) !== (b > u)) { const t = (u - a) / (b - a); at.push((ax + (bx - ax) * t) * vx + (ay + (by - ay) * t) * vy); } }); return at.length > 1 ? [Math.min(...at), Math.max(...at)] : null; };
  const box = (u, from, to, up, h, w, n) => { const p = [ux * u + vx * from, uy * u + vy * from], q = [ux * u + vx * to, uy * u + vy * to]; if (to - from > 0.02) out.push(mat ? uprightBox(p[0], p[1], q[0], q[1], terrain, up, h, w, false, n, on) : _boxBetween(p[0], p[1], q[0], q[1], terrain, up, h, w, 0, on)); };
  const wide = hi - lo, beams = Math.max(2, Math.ceil(wide / BRIDGE.each) + 1), high = Math.min(BRIDGE.beam[1], 0.52 * (deep || 0.3) + 0.02);
  for (let k = 0; k < beams; k++) { const u = lo + 0.09 + (wide - 0.18) * k / (beams - 1), r = reach(u); if (r) box(u, r[0] + 0.04, r[1] - 0.04, top - BRIDGE.board - 0.002 - high, high, BRIDGE.beam[0], k * 3 + 1); }
  // Its boards' own ends, the thickness of them.
  for (const u of [lo + 0.012, hi - 0.012]) { const r = reach(u); if (r) box(u, r[0], r[1], top - BRIDGE.board, BRIDGE.board - 0.001, 0.02, 2); }
  for (const u of [lo + 0.075, hi - 0.075]) {
    const r = reach(u), [thick, long, each] = BRIDGE.block; if (!r) continue;
    const many = Math.max(2, Math.ceil((r[1] - r[0]) / each) + 1);
    for (let k = 0; k < many; k++) { const v = r[0] + long / 2 + 0.03 + (r[1] - r[0] - long - 0.06) * k / (many - 1); box(u, v - long / 2, v + long / 2, top + 0.002, thick, BRIDGE.kerb, k); }
    box(u, r[0] + 0.015, r[1] - 0.015, top + thick, BRIDGE.kerb, BRIDGE.kerb, 5);
  }
  return { geos: out, mat };
}
// A deck is one step up (src/scene_kinds.py, DECK_M): its floor stands a little past the
// boards that close it in, which are nailed round what carries it. `joist`: one that stands at a height has boards that
// high, and is open under them (02ya-deck.js, V5.42).
function deckEdge(ring, lift, terrain, snow, on, joist) {
  const mat = typeof uprightMat === 'function' ? uprightMat('boards', 'boards', UP_WOOD.deck, snow) : null, out = [], thick = 0.028, top = lift + _SITE_LIFT_M * (SURFACE_LOOK.deck.rank + 1);
  const area = ring.reduce((s, p, i) => { const q = ring[(i + 1) % ring.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0), way = area > 0 ? ring : ring.slice().reverse(), n = way.length;
  const inset = (by) => way.map((p, i) => {
    const a = way[(i + n - 1) % n], b = way[(i + 1) % n], one = (q, r) => { const dx = r[0] - q[0], dy = r[1] - q[1], l = Math.hypot(dx, dy) || 1; return [dy / l, -dx / l]; };
    const u = one(a, p), v = one(p, b), mx = u[0] + v[0], my = u[1] + v[1], l = Math.hypot(mx, my) || 1, k = Math.min(1.5, 1 / Math.max(0.4, (mx * v[0] + my * v[1]) / l));
    return [p[0] - mx / l * k * by, p[1] - my / l * k * by];
  });
  // The outside closes at each corner: where it is near square one board runs past and the next comes up to it, else both to where they meet.
  const past = (pts, w) => pts.map((p, i) => { const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n], t = Math.atan2((p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0]), (p[0] - a[0]) * (b[0] - p[0]) + (p[1] - a[1]) * (b[1] - p[1])), k = t > 0 ? w / 2 * Math.tan(Math.min(2, t) / 2) : 0; return t > 1.05 ? [k + 0.0015, -k] : [k, k]; });
  const side = (at, up, h, w, from) => at.forEach((s, i) => { const e = at[(i + 1) % n], l = Math.hypot(e[0] - s[0], e[1] - s[1]) || 1, run = past(at, w), ux = (e[0] - s[0]) / l, uy = (e[1] - s[1]) / l, u = run[i][1], v = run[(i + 1) % n][0], p = [s[0] - ux * u, s[1] - uy * u], q = [e[0] + ux * v, e[1] + uy * v]; if (l > w) out.push(mat ? uprightBox(p[0], p[1], q[0], q[1], terrain, up, h, w, false, i * 3 + from, on) : _boxBetween(p[0], p[1], q[0], q[1], terrain, up, h, w, 0, on)); });
  side(inset(0.02), top - thick - 0.001, thick, 0.04, 1);             // the ends of its floor
  // And the board under them, in their shade: clear of the wet ground, with the dark under the deck below it (V5.12: it
  // ran straight down into the turf). What closes that dark stands well back.
  const clear = joist ? top - thick - 0.012 - joist : Math.min(0.045, top * 0.25);
  side(inset(0.052), clear, top - thick - 0.012 - clear, 0.03, 2);
  if (!joist) side(inset(0.15), 0, clear + 0.05, 0.02, 3);
  return { geos: out, mat, inset };
}

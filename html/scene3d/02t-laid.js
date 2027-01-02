// html/scene3d/02t-laid.js — stone, brick and boards that somebody laid (V5.12, F431).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// A path, a patio and a wall were each one picture of stones, as wide as the thing
// and cut off where it ended: a flagstone sliced dead straight down its middle, a
// wall that ended in half a stone. Whoever lays them does the opposite. Every stone
// of a path is whole and has an edge of its own, a patio's cut pavers are held by a
// row of whole ones, and a wall is begun at its ends and its corners. So:
//
//   flagsIn(ring)          the stones of a path, each an outline of its own; the same for the same path
//   flagsLaid(group, …)    those, on a bed of grit: a surface of its own (`flag_bed`, 02c-site.js asks)
//   courseLaid(group, …)   a row of whole pavers round the ones that are cut
//   wallLaid(group, …)     a wall of blocks, each as deep as the wall is (tools/yard_things/stones.py)
//   boardsLaid(group, …)   a deck's floor, board by board, along its longest side
//
// Which stone lies where is nobody's record and is not drawn as one: a path is of the
// size and the kind it was drawn with. Under snow, and at Stylised, they are the
// pictures they were (02g-ground.js, 02i-uprights.js).

// `each`: how far from the middle of one flag to the next; `joint`: between two; `proud`: how far over their bed they lie.
const FLAG = { each: 0.47, joint: 0.03, proud: [0, 0.005], edge: 0.0034, most: 1000, tones: ['#b9ab93', '#a79f8e', '#c4b8a0', '#9d9585', '#b1a18d', '#aca596'] };
const COURSE = { long: 0.2, wide: 0.1 };                // a paver on its end, and beside the next
const WALL = { rows: [0.1, 0.19], long: [0.2, 0.46], gap: 0.006, bond: 0.09, most: 1100, tones: ['#9a958c', '#8b867d', '#aba596', '#7f7b74', '#a39b8b', '#918f8a', '#a08f7e'] };

GROUND_LOOK.flag_bed = { of: 'grit', vary: [0.08, 0.16, 0.1], shine: 0.01, glow: 0, cut: true, shore: true };
SURFACE_LOOK.flag_bed = Object.assign({}, SURFACE_LOOK.gravel, { base: '#847660' });
UPRIGHT_LOOK.course = { vary: [0.07, 0.2, 0.08], shine: 0.02, glow: 0, face: true };

// ── where a path's stones lie ───────────────────────────────────────────────

// How far (x, y) is from a ring's nearest side, that side's way out, and the same of the nearest that runs another way.
function _ldEdges(ring, x, y) {
  const out = [];
  for (let i = 0; i < ring.length; i++) {
    const [ax, ay] = ring[i], [bx, by] = ring[(i + 1) % ring.length], dx = bx - ax, dy = by - ay, l = Math.hypot(dx, dy); if (l < 1e-6) continue;
    const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (l * l))), px = ax + dx * t, py = ay + dy * t; let nx = dy / l, ny = -dx / l;
    if (_inRing(ax + dx / 2 + nx * 0.01, ay + dy / 2 + ny * 0.01, ring)) { nx = -nx; ny = -ny; }
    out.push([Math.hypot(x - px, y - py), nx, ny, px, py]);
  }
  out.sort((a, b) => a[0] - b[0]);
  const other = out.find((e) => e[1] * out[0][1] + e[2] * out[0][2] < 0.8);
  return other ? [out[0], other] : [out[0]];
}
// What of a convex outline lies where a x + b y <= c.
function _ldCut(ring, a, b, c) {
  const out = [];
  for (let i = 0; i < ring.length; i++) {
    const p = ring[i], q = ring[(i + 1) % ring.length], u = a * p[0] + b * p[1] - c, v = a * q[0] + b * q[1] - c;
    if (u <= 0) out.push(p);
    if ((u < 0 && v > 0) || (u > 0 && v < 0)) { const t = u / (u - v); out.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); }
  }
  return out;
}
// Its corners worn round and its sides not quite straight.
function _ldWorn(ring, rng) {
  const P = ring.filter((p, i) => { const q = ring[(i + 1) % ring.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 0.03; }), n = P.length, out = []; if (n < 3) return null;
  for (let i = 0; i < n; i++) {
    const o = P[(i + n - 1) % n], p = P[i], q = P[(i + 1) % n], lo = Math.hypot(p[0] - o[0], p[1] - o[1]), lq = Math.hypot(q[0] - p[0], q[1] - p[1]);
    const at = (t, w, l) => [p[0] + (w[0] - p[0]) * t / l, p[1] + (w[1] - p[1]) * t / l], r = (0.022 + 0.035 * rng()), a = at(Math.min(r, lo * 0.3), o, lo), b = at(Math.min(r * (0.7 + 0.6 * rng()), lq * 0.3), q, lq);
    out.push(a, [(a[0] + b[0] + 2 * p[0]) / 4, (a[1] + b[1] + 2 * p[1]) / 4], b);
    for (const t of lq > 0.2 ? [0.42, 0.64] : lq > 0.11 ? [0.5] : []) { const d = (rng() - 0.55) * 0.016, m = at(lq * t, q, lq); out.push([m[0] + (q[1] - p[1]) / lq * d, m[1] - (q[0] - p[0]) / lq * d]); }
  }
  return out;
}

const _ldKept = new Map();
function flagsIn(ring) {
  const key = JSON.stringify(ring); if (_ldKept.has(key)) return _ldKept.get(key);
  const area = _tuftArea(ring), c = Math.max(FLAG.each, Math.sqrt(area / FLAG.most)), rng = mulberry32((Math.round(ring[0][0] * 100) * 7919) ^ Math.round(ring[0][1] * 100) ^ 0x1a6), seeds = [];
  const free = (x, y, d) => { for (const s of seeds) if (Math.abs(s[0] - x) < d && Math.hypot(s[0] - x, s[1] - y) < d) return false; return true; };
  // First along its sides, so that nobody has to cut a stone there; then what is left in the middle.
  let long = 0; const from = ring.map((p, i) => { const q = ring[(i + 1) % ring.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]); long += l; return [long - l, l]; }), n = Math.max(3, Math.round(long / (c * 1.03)));
  for (let k = 0; k < n; k++) {
    const s = (k + 0.5 + 0.36 * (rng() - 0.5)) * long / n, i = from.findIndex(([a, l]) => s >= a && s <= a + l); if (i < 0) continue;
    const [ax, ay] = ring[i], [bx, by] = ring[(i + 1) % ring.length], t = (s - from[i][0]) / (from[i][1] || 1), x = ax + (bx - ax) * t, y = ay + (by - ay) * t, [e] = _ldEdges(ring, x + (by - ay) * 1e-6, y - (bx - ax) * 1e-6), d = c * (0.36 + 0.14 * rng());
    const px = x - e[1] * d, py = y - e[2] * d; if (_inRing(px, py, ring) && free(px, py, 0.68 * c)) seeds.push([px, py, rng()]);
  }
  const box = _tuftBox(ring, 0), step = c / 3.2, some = [];
  for (let y = box[1]; y < box[3]; y += step) for (let x = box[0]; x < box[2]; x += step) some.push([x + rng() * step, y + rng() * step, rng()]);
  some.sort((a, b) => a[2] - b[2]);
  for (const near of [0.95, 0.78]) for (const [x, y] of some) if (free(x, y, near * c) && _inRing(x, y, ring) && _ldEdges(ring, x, y)[0][0] > 0.34 * c) seeds.push([x, y, rng()]);
  const out = [];
  for (const s of seeds) {
    const [x, y, big] = s, r = 1.4 * c; let cell = [[x - r, y - r], [x + r, y - r], [x + r, y + r], [x - r, y + r]];
    for (const o of seeds) {
      if (o === s) continue;
      const dx = o[0] - x, dy = o[1] - y, d = Math.hypot(dx, dy); if (d > 2.4 * c) continue;
      // Half way to the next, nearer to the smaller of the two, and half a joint short of it.
      cell = _ldCut(cell, dx / d, dy / d, (x * dx + y * dy) / d + d / 2 + (big - o[2]) * 0.11 * c - FLAG.joint / 2);
    }
    // To its own side of the path: about where that is, and at an angle of its own.
    for (const e of _ldEdges(ring, x, y)) if (e[0] < 1.1 * c) {
      const a = (rng() - 0.5) * 0.3, nx = e[1] * Math.cos(a) - e[2] * Math.sin(a), ny = e[1] * Math.sin(a) + e[2] * Math.cos(a); cell = _ldCut(cell, nx, ny, nx * e[3] + ny * e[4] + (rng() - 0.45) * 0.07);
    }
    if (cell.length < 3 || _tuftArea(cell) < 0.012) continue;
    const worn = _ldWorn(cell, rng); if (worn) out.push(worn);
  }
  if (_ldKept.size > 60) _ldKept.clear();
  _ldKept.set(key, out);
  return out;
}

// Whether a surface's stones lie as themselves this month.
function flagsLie(s, month) { return !!(s.kind === 'flagstone' && s.ring && s.ring.length > 2 && QUALITY > 0 && !seasonSnow(month || 6) && typeof THINGS !== 'undefined' && THINGS.told && THINGS.told.looks.flag); }

// What makes `look`'s own even colour the one named, as the number its points carry (128 is once).
function _ldTone(look, hex) { const m = THINGS.told.looks[look].mean, want = new THREE.Color(hex), is = new THREE.Color().setRGB(m[0] / 255, m[1] / 255, m[2] / 255, THREE.SRGBColorSpace); return [want.r / is.r, want.g / is.g, want.b / is.b].map((v) => 128 * v); }

function wallTone(rng) { return _ldLit(_ldTone('flag', WALL.tones[Math.floor(rng() * WALL.tones.length)]), (0.98 + 0.2 * rng()) / 128); }
function _ldLit(tone, k) { return tone.map((v) => v * k); }

function flagsLaid(group, s, terrain) {
  const flags = flagsIn(s.ring), up = 0.004 + (s.lift_m || 0), S = THINGS.told.looks.flag.m, tones = FLAG.tones.map((h) => _ldTone('flag', h)), pos = [], nor = [], uv = [], col = [], ix = [];
  if (!flags.length) return 0;
  flags.forEach((ring, f) => {
    const rng = mulberry32((Math.round(ring[0][0] * 1000) * 7919) ^ Math.round(ring[0][1] * 1000)), n = ring.length, mx = ring.reduce((a, p) => a + p[0], 0) / n, my = ring.reduce((a, p) => a + p[1], 0) / n;
    const g = groundHeightAt(mx, my, terrain) + up + FLAG.proud[0] + (FLAG.proud[1] - FLAG.proud[0]) * rng(), sx = (groundHeightAt(mx + 0.2, my, terrain) - groundHeightAt(mx - 0.2, my, terrain)) / 0.4 + (rng() - 0.5) * 0.02, sy = (groundHeightAt(mx, my + 0.2, terrain) - groundHeightAt(mx, my - 0.2, terrain)) / 0.4 + (rng() - 0.5) * 0.02;
    const tone = tones[Math.floor(rng() * tones.length)], light = 0.92 + 0.18 * rng(), a = rng() * 6.283, ca = Math.cos(a) / S, sa = Math.sin(a) / S, du = rng(), dv = rng(), v0 = pos.length / 3;
    const put = (x, y, z, nx, ny, nz, l, sees, ex, ey) => { const h = Math.hypot(nx, ny, nz), p = x - (ex || 0) * z, q = y - (ey || 0) * z; pos.push(x, g + (x - mx) * sx + (y - my) * sy + z, -y); nor.push(nx / h, nz / h, -ny / h); uv.push(p * ca - q * sa + du, p * sa + q * ca + dv); col.push(Math.min(255, tone[0] * light * l), Math.min(255, tone[1] * light * l), Math.min(255, tone[2] * light * l), 255 * sees); };
    put(mx, my, 0.002 * rng(), -sx, -sy, 1, 1.03, 1);
    const wave = [rng() * 6.28, rng() * 6.28];
    // Its face, flat to within a finger of its rim (turned down from two thirds out, each was a cushion); its worn edge, its side, and what is down in the grit.
    for (const [share, inn, z, out, l, sees] of [[1, 0.017, 0.0007, 0.02, 1.02, 1], [1, FLAG.edge, 0, 0.34, 0.97, 0.97], [1, 0, -FLAG.edge * 0.9, 1.6, 0.8, 0.6], [1, -0.002, -0.0125, 3, 0.52, 0.3]]) ring.forEach(([x, y], i) => {
      const [px, py] = ring[(i + n - 1) % n], [qx, qy] = ring[(i + 1) % n], w = Math.hypot(qx - px, qy - py) || 1, ox = (qy - py) / w, oy = -(qx - px) / w, k = share, side = (x - mx) * ox + (y - my) * oy > 0 ? 1 : -1;
      put(mx + (x - mx) * k - ox * side * inn, my + (y - my) * k - oy * side * inn, z + (inn > 0.01 ? 0.0009 * Math.sin(i * 0.9 + wave[0]) : 0), ox * side * out - sx + 0.03 * Math.sin(i * 1.7 + wave[1]), oy * side * out - sy + 0.03 * Math.cos(i * 1.3 + wave[0]), 1, l, sees, ox * side, oy * side);       // the sheet goes on down over the edge
    });
    const turn = (() => { let t = 0; for (let i = 0; i < n; i++) { const p = ring[i], q = ring[(i + 1) % n]; t += p[0] * q[1] - q[0] * p[1]; } return t > 0; })(), tri = (p, q, r) => (turn ? ix.push(p, q, r) : ix.push(p, r, q));
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; tri(v0, v0 + 1 + i, v0 + 1 + j); for (let k = 0; k < 3; k++) { const o = v0 + 1 + k * n; tri(o + i, o + n + i, o + j); tri(o + j, o + n + i, o + n + j); } }
  });
  const geo = new THREE.BufferGeometry(), v = pos.length / 3;
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(col), 4, true)); geo.setAttribute('aDry', new THREE.BufferAttribute(new Uint8Array(v), 1, true)); geo.setIndex(ix);
  const mesh = new THREE.Mesh(geo, thingMat('flag', 'low'));
  mesh.name = 'flagstones'; mesh.receiveShadow = true; mesh.userData.count = flags.length;
  group.add(mesh);
  return flags.length;
}

// ── a row of whole pavers round the cut ones ────────────────────────────────

function courseLaid(group, s, terrain, month) {
  const ring = s.ring, n = ring ? ring.length : 0, snow = seasonSnow(month || 6), mat = n > 2 && QUALITY > 0 && !snow && typeof uprightMat === 'function' ? uprightMat('course', 'course', null, false) : null, W = COURSE.long;
  if (!mat) return 0;
  let turn = 0; for (let i = 0; i < n; i++) { const p = ring[i], q = ring[(i + 1) % n]; turn += p[0] * q[1] - q[0] * p[1]; }
  const P = turn > 0 ? ring : ring.slice().reverse(), way = P.map((p, i) => { const q = P[(i + 1) % n], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1e-6; return [(q[0] - p[0]) / l, (q[1] - p[1]) / l, l]; });
  // In from corner i by the row's width along both its sides.
  const inn = P.map(([x, y], i) => { const a = way[(i + n - 1) % n], b = way[i], nx = -(a[1] + b[1]), ny = a[0] + b[0], k = 2 * W / Math.max(0.5, nx * nx + ny * ny); return [x + nx * k, y + ny * k]; });
  // (1: a square corner of it, -1: one that goes in, 0: neither, and there they meet along a slant.)
  const square = (i) => { const p = way[i], q = way[(i + 1) % n]; return Math.abs(p[0] * q[0] + p[1] * q[1]) < 0.06 && p[2] > 3 * W && q[2] > 3 * W ? Math.sign(p[0] * q[1] - p[1] * q[0]) : 0; };
  const up = _SITE_LIFT_M * (SURFACE_LOOK.pavers.rank + 1) + (s.lift_m || 0) + 0.004, pos = [], nor = [], face = [], tan = [], ix = [];
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n, [dx, dy, l] = way[i], a = P[i], b = P[j], c = inn[j], d = inn[i], h = (i + n - 1) % n, one = square(h), two = square(i);
    // At a square corner one side's bricks run on to the end and the other's begin beside them, as they are laid: cut to
    // meet along a slant, the last ones were slivers.
    const from = one ? Math.max(0, one) * W : (d[0] - a[0]) * dx + (d[1] - a[1]) * dy, last = two < 0 ? l + W : l, to = two ? last : (c[0] - a[0]) * dx + (c[1] - a[1]) * dy, first = one > 0 ? W : 0;
    if (l < 0.02 || to <= from) continue;
    const many = Math.max(1, Math.round(l / COURSE.wide)), k = many * COURSE.wide / l, cuts = Math.max(1, Math.ceil(l / 0.8)), col = (i % 6) * W;
    const put = (x, y, u, v) => { pos.push(x, groundHeightAt(x, y, terrain) + up, -y); nor.push(0, 1, 0); face.push(col + 0.001 + u * 0.99, v * k + i * 0.3, 0.02, 0); tan.push(-dy, 0, -dx); };
    for (let q = 0; q <= cuts; q++) { const t = q / cuts, o = first + (last - first) * t, e = from + (to - from) * t; put(a[0] + dx * o, a[1] + dy * o, 0, o); put(a[0] + dx * e - dy * W, a[1] + dy * e + dx * W, W, e); if (q) { const z = pos.length / 3 - 4; ix.push(z, z + 2, z + 1, z + 1, z + 2, z + 3); } }
  }
  const geo = new THREE.BufferGeometry(), set = (name, all, size) => geo.setAttribute(name, new THREE.Float32BufferAttribute(all, size));
  set('position', pos, 3); set('normal', nor, 3); set('uv', new Float32Array(pos.length / 3 * 2), 2); set('aFace', face, 4); set('aTan', tan, 3); geo.setIndex(ix);
  const mesh = new THREE.Mesh(geo, mat); mesh.name = 'paver-course'; mesh.receiveShadow = true; group.add(mesh);
  return pos.length / 3;
}

// ── a wall of blocks ────────────────────────────────────────────────────────

const _LD_CORE = (() => { const g = new THREE.BoxGeometry(1, 1, 1), n = g.attributes.position.count; return { look: 'flag', group: 'core', n, pos: new Float32Array(g.attributes.position.array), nor: new Float32Array(g.attributes.normal.array), uv: new Float32Array(2 * n), col: new Uint8Array(4 * n).fill(30), idx: new Uint32Array(g.index.array) }; })();

// The blocks of the walls `[points, height, width]`, as thingsJoined takes them, or null where they are not to be had or would be
// too many. Laid course on course, no joint over a joint, each course's end stone running out past the other's at a corner by turns.
function wallSet(walls) {
  const set = QUALITY > 0 && typeof THINGS !== 'undefined' && THINGS.told ? (THINGS.made.get('rocks') || []).filter((p) => p.group[0] === 'w') : [];
  return set.length && walls.reduce((n, [p, h]) => n + p.slice(1).reduce((l, q, i) => l + Math.hypot(q[0] - p[i][0], q[1] - p[i][1]), 0) * h / (0.145 * 0.28), 0) <= WALL.most ? set : null;
}
function wallLaid(walls, terrain) {
  const set = wallSet(walls), all = [];
  if (!set) return null;
  const tones = WALL.tones.map((h) => _ldTone('flag', h).map((v) => v / 128));
  for (const [pts, h, w] of walls) {
    const n = pts.length - 1, shut = n > 2 && Math.hypot(pts[0][0] - pts[n][0], pts[0][1] - pts[n][1]) < 0.01, rng = mulberry32((Math.round(pts[0][0] * 100) * 7919) ^ Math.round(pts[0][1] * 100) ^ 0x33);
    const rows = []; let sum = 0; while (sum < h - WALL.rows[0] * 0.6) { const r = _gdBetween(rng, WALL.rows); rows.push(r); sum += r; } rows.sort((a, b) => b - a + (rng() - 0.5) * 0.09);       // the big ones low down, mostly
    const head = pts.slice(1).map((q, i) => Math.atan2(q[1] - pts[i][1], q[0] - pts[i][0])), turns = pts.map((_, i) => { if (!shut && (i === 0 || i === n)) return null; const t = head[i % n] - head[(i + n - 1) % n]; return Math.atan2(Math.sin(t), Math.cos(t)); });
    for (let i = 0; i < n; i++) {
      const [ax, ay] = pts[i], [bx, by] = pts[i + 1], l = Math.hypot(bx - ax, by - ay); if (l < 0.05) continue;
      const ga = groundHeightAt(ax, ay, terrain), gb = groundHeightAt(bx, by, terrain), way = Math.atan2(by - ay, bx - ax), turn = new THREE.Matrix4().makeRotationY(way).multiply(new THREE.Matrix4().makeRotationZ(Math.atan2(gb - ga, l))), dx = (bx - ax) / l, dy = (by - ay) / l;
      const put = (part, along, up, sx, sy, sz, tone, off, flip, roll) => all.push({ part, along: part === _LD_CORE ? 1 : sx, id: 'wall', tone, foot: [-1e3, 1], dry: 1,
        at: new THREE.Matrix4().makeTranslation(ax + dx * along - dy * off, ga + (gb - ga) * along / l + up, -(ay + dy * along + dx * off)).multiply(turn).multiply(new THREE.Matrix4().makeRotationZ(roll || 0)).multiply(new THREE.Matrix4().makeRotationY(flip ? Math.PI : 0)).multiply(new THREE.Matrix4().makeScale(sx, sy, sz)) });
      // How far past its corner this length of it runs at either end: to where the two outer faces meet; and where they meet near
      // square, each course by turns goes all the way through and the other's comes up to it.
      const reach = (k, q) => { const t = turns[(i + q) % (shut ? n : n + 1)]; if (t === null) return 0; const r = w / 2 * Math.tan(Math.min(2, Math.abs(t)) / 2); return Math.abs(t) > 1.1 && (k + q) % 2 === 0 ? -r : r; };
      const c0 = turns[i] === null ? 0.045 : 0, c1 = turns[(i + 1) % (shut ? n : n + 1)] === null ? 0.045 : 0; put(_LD_CORE, (l + c0 - c1) / 2, h / 2 - 0.01, l - c0 - c1 + 0.001, h - 0.01, w - 0.07, [1, 0.94, 0.86], 0, false);
      let up = -0.012, was = [], and = [], through = [];
      const highs = rows.map((r) => r * (h + 0.012) / sum), least = WALL.long[0] * 0.75, off = (list, c) => list.reduce((d, p) => Math.min(d, Math.abs(p - c)), 1);
      const stone = (x0, x1, y0, tall) => { const long = x1 - x0 - WALL.gap; if (long > 0.03) put(set[Math.floor(rng() * set.length)], (x0 + x1) / 2, y0 + tall / 2, long / 0.34, (tall - WALL.gap) / 0.145, (w * 0.975 + (rng() - 0.5) * 0.034) / 0.2, _ldLit(tones[Math.floor(rng() * tones.length)], 0.82 + 0.3 * rng()), (rng() - 0.5) * 0.052, rng() < 0.5, (rng() - 0.5) * 0.03); };
      // Joints from x0 to x1. Of a few lengths the next stone could have, the one whose joint comes farthest from those in
      // the two courses under it: five centimetres off the last one only, and a seam wandered up the whole wall.
      const joints = (x0, x1) => {
        const cuts = [x0];
        while (x1 - cuts[cuts.length - 1] > WALL.long[0] + least) {
          const last = cuts[cuts.length - 1]; let best = 0, far = -1;
          for (let q = 0; q < 7 && far < WALL.bond; q++) { const c = last + Math.min(_gdBetween(rng, WALL.long), x1 - last - least), d = Math.min(off(was, c), 2 * off(and, c)); if (d > far) { far = d; best = c; } }
          cuts.push(best);
        }
        cuts.push(x1); return cuts;
      };
      // Nobody sorts a heap of stones into courses that run level from end to end (V5.12: that was a wall of bricks): here
      // and there one is as high as two courses, and there two or three thin ones make up the height of one.
      highs.forEach((high, k) => {
        const a = -reach(k, 0), b = l + reach(k, 1), stands = through, all_ = []; through = []; let from = a;
        for (const [x0, x1] of [...stands, [b, b]]) {
          const cuts = x0 - from > 0.03 ? joints(from, x0) : []; all_.push(...cuts);
          for (let c = 0; c + 1 < cuts.length; c++) {
            const p = cuts[c], q = cuts[c + 1], long = q - p, ends = p < a + 0.01 || q > b - 0.01, luck = rng(), after = through.length ? p - through[through.length - 1][1] : 1;
            if (!ends && luck < 0.2 && k + 1 < highs.length && long > 0.17 && long < 0.4 && after > 0.35) { stone(p, q, up, high + highs[k + 1]); through.push([p, q]); }
            else if (luck > 0.74 && high > 0.115 && long > 0.2) { const t = high * (0.4 + 0.2 * rng()), m = p + long * (0.36 + 0.28 * rng()), low = rng() < 0.5; for (const [y0, tall, two] of [[up, t, low], [up + t, high - t, !low]]) if (two && long > 0.26) { stone(p, m, y0, tall); stone(m, q, y0, tall); } else stone(p, q, y0, tall); }
            else stone(p, q, up, high);
          }
          from = x1;
        }
        and = was; was = all_; up += high;
      });
    }
  }
  return all;
}

// ── a deck's floor ──────────────────────────────────────────────────────────

// `wide`: a board; `gap`: between two; `joist`: from one joist to the next, where boards end and screws go in; `long`: the lengths they are sold in, so a deck no longer than the last has no joint at all.
const BOARD = { look: 'cedar', wide: 0.138, gap: 0.0054, joist: 0.4, long: [2.4, 3.6, 4.8], most: 1500, tones: ['#a08469', '#a98e72', '#917760', '#a58f79', '#9a8068', '#8e7c69', '#ab9076'] };
function boardsLie(s, month) { return !!(s.kind === 'deck' && s.ring && s.ring.length > 2 && QUALITY > 0 && !seasonSnow(month || 6) && typeof THINGS !== 'undefined' && THINGS.told && THINGS.told.looks[BOARD.look]); }

// Where they lie: `{way, from, rows: [{v0, v1, pieces: [[[va, u at its start, u at its end], [vb, …]], starts at a joint, ends at one, its number]}]}`,
// u along them and v across, metres. Whole boards from one side to the other; no joint beside another; each joint on a joist.
// `along`: the way they lie, where that is not the longest side's (a footbridge's go across it, V5.21).
function boardsIn(ring, along) {
  const n = ring.length; let best = 0, way = [1, 0], from = ring[0];
  ring.forEach((p, i) => { const q = ring[(i + 1) % n], l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (l > best + 0.02) { best = l; way = [(q[0] - p[0]) / l, (q[1] - p[1]) / l]; from = p; } });
  if (along) way = [along[0], along[1]];
  const [dx, dy] = way, P = ring.map(([x, y]) => [(x - from[0]) * dx + (y - from[1]) * dy, (y - from[1]) * dx - (x - from[0]) * dy]), us = P.map((p) => p[0]), vs = P.map((p) => p[1]);
  const lo = Math.min(...vs), hi = Math.max(...vs), a = Math.min(...us), b = Math.max(...us), many = Math.max(1, Math.round((hi - lo) / (BOARD.wide + BOARD.gap))), pitch = (hi - lo) / many, rng = mulberry32((Math.round(from[0] * 100) * 7919) ^ Math.round(from[1] * 100) ^ 0xb0a), rows = [];
  const cross = (c) => { const out = []; for (let i = 0; i < n; i++) { const [ua, va] = P[i], [ub, vb] = P[(i + 1) % n]; if ((va > c) !== (vb > c)) out.push(ua + (c - va) * (ub - ua) / (vb - va)); } return out.sort((p, q) => p - q); };
  let first = -1;
  for (let r = 0; r < many; r++) {
    const v0 = lo + r * pitch, v1 = v0 + pitch, joints = [], pieces = [], at = [v0, v1];
    // Each row begins with another length than the one beside it, and goes on with the longest.
    first = first < 0 ? Math.floor(rng() * 3) : (first + 1 + Math.floor(rng() * 2)) % 3;
    if (b - a > BOARD.long[2] + 0.1) for (let u = a + BOARD.long[first]; u < b - 0.7; u += BOARD.long[2]) joints.push(u);
    // Cut across wherever its outline turns, or meets a joint, so that what lies between two cuts has four straight sides.
    P.forEach(([ua, va], i) => { const [ub, vb] = P[(i + 1) % n]; at.push(va); for (const j of joints) if ((ua < j) !== (ub < j)) at.push(va + (j - ua) * (vb - va) / (ub - ua)); });
    const cuts = at.filter((v) => v >= v0 && v <= v1).sort((p, q) => p - q).filter((v, i, all) => !i || v - all[i - 1] > 1e-4), ends = [-1e9, ...joints, 1e9];
    for (let k = 0; k + 1 < cuts.length; k++) {
      const e = Math.min(1e-5, (cuts[k + 1] - cuts[k]) / 4), p = cross(cuts[k] + e), q = cross(cuts[k + 1] - e);
      for (let i = 0; i + 1 < Math.min(p.length, q.length); i += 2) for (let j = 0; j + 1 < ends.length; j++) {
        const [s, t] = [ends[j], ends[j + 1]], c = (x) => Math.min(t, Math.max(s, x)), pa = c(p[i]), pb = c(p[i + 1]), qa = c(q[i]), qb = c(q[i + 1]);
        if (pb - pa > 1e-3 || qb - qa > 1e-3) pieces.push([[cuts[k], pa, pb], [cuts[k + 1], qa, qb], s > -1e8 && pa <= s + 1e-6 && qa <= s + 1e-6 ? s : null, t < 1e8 && pb >= t - 1e-6 && qb >= t - 1e-6 ? t : null, j]);
      }
    }
    rows.push({ v0, v1, pieces });
  }
  return { way, from, at: a, rows };
}

function boardsLaid(group, s, terrain) {
  const { way: [dx, dy], from, at, rows } = boardsIn(s.ring, s.spans), on = liesOn(s), S = THINGS.told.looks[BOARD.look].m, up = _SITE_LIFT_M * (SURFACE_LOOK.deck.rank + 1) + s.lift_m + 0.003, tones = BOARD.tones.map((h) => _ldTone(BOARD.look, h)), pos = [], nor = [], uv = [], col = [], board = [], ends = [], ix = [];
  if (rows.length > BOARD.most) return 0;
  let many = 0;
  rows.forEach(({ v0, v1, pieces }, r) => {
    const own = new Map();
    for (const [p, q, start, end, j] of pieces) {
      if (!own.has(j)) { const rng = mulberry32((r * 7919) ^ (j * 104729) ^ 0x5b), tone = tones[Math.floor(rng() * tones.length)]; own.set(j, { tone: _ldLit(tone, 0.9 + 0.22 * rng()), strip: Math.floor(rng() * 6), side: 0.003 + 0.02 * rng(), run: rng(), turn: rng() < 0.5 ? -1 : 1, high: 0.0024 * (rng() - 0.5), lean: 0.03 * (rng() - 0.5), dip: 0.012 * (rng() - 0.5) }); many++; }
      const o = own.get(j), cuts = terrain ? Math.max(1, Math.ceil(Math.max(p[2] - p[1], q[2] - q[1]) / 0.8)) : 1, first = pos.length / 3;
      for (let c = 0; c <= cuts; c++) for (const [v, ua, ub] of [p, q]) {
        const u = ua + (ub - ua) * c / cuts, x = from[0] + u * dx - v * dy, y = from[1] + u * dy + v * dx, off = v - (v0 + v1) / 2;
        pos.push(x, on(x, y, terrain) + up + o.high + o.lean * off, -y); nor.push(o.dip * dx + o.lean * dy, 1, -(o.dip * dy - o.lean * dx));
        uv.push(o.turn * u / S + o.run, 1 - o.strip / 6 - (o.side + v - v0) / S); col.push(...o.tone.map((k) => Math.min(255, k)), 255); board.push(off, (v1 - v0) / 2, u - at, 0); ends.push(start === null ? 9 : u - start, end === null ? 9 : end - u);
      }
      for (let c = 0; c < cuts; c++) { const k = first + 2 * c; ix.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); }
    }
  });
  const geo = new THREE.BufferGeometry(), v = pos.length / 3, set = (name, all, size) => geo.setAttribute(name, new THREE.Float32BufferAttribute(all, size));
  set('position', pos, 3); set('normal', nor, 3); set('uv', uv, 2); set('aBoard', board, 4); set('aEnds', ends, 2);
  geo.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(col), 4, true)); geo.setAttribute('aDry', new THREE.BufferAttribute(new Uint8Array(v), 1, true)); geo.setIndex(ix);
  const mesh = new THREE.Mesh(geo, thingMat(BOARD.look, 'boards'));
  mesh.name = 'deck_floor'; mesh.receiveShadow = true; mesh.castShadow = !!(s.spans || s.level); mesh.userData.count = many;      // (the water's stones lie in its shade)
  group.add(mesh);
  return many;
}

// The gap between two boards, its eased edges and their screws are drawn by how much of a dot each fills: a line five millimetres
// wide that is drawn or not drawn breaks into dashes as soon as somebody steps back.
const _TG_HOW = {
  low: null,          // as it is, and pulled a little toward the eye: it lies a finger over the ground (thingMat)
  boards(shader) {
    const f = (v) => v.toFixed(5);
    shader.vertexShader = 'attribute vec4 aBoard;\nattribute vec2 aEnds;\nvarying vec4 vTgB; varying vec2 vTgE;\n' + shader.vertexShader.replace('vTgDry = aDry;', 'vTgDry = aDry; vTgB = aBoard; vTgE = aEnds;');
    shader.fragmentShader = `varying vec4 vTgB; varying vec2 vTgE;
float bdShare( float s, float h, float f ) { return ( clamp( s + 0.5 * f, - h, h ) - clamp( s - 0.5 * f, - h, h ) ) / f; }
` + shader.fragmentShader.replace('float tgSees = vColor.a;', `float tgSees = vColor.a;
float bdF = max( length( vec2( dFdx( vTgB.x ), dFdy( vTgB.x ) ) ), 1e-5 ), bdL = max( length( vec2( dFdx( vTgB.z ), dFdy( vTgB.z ) ) ), 1e-5 );
float bdS = vTgB.y - abs( vTgB.x ), bdE = min( vTgE.x, vTgE.y );
float bdGap = max( bdShare( bdS, ${f(BOARD.gap / 2)}, bdF ), bdShare( bdE, 0.0011, bdL ) ), bdEase = max( 0.0, bdShare( bdS, ${f(BOARD.gap / 2 + 0.0042)}, bdF ) - bdGap );
float bdA = bdE < 0.06 ? abs( bdE - 0.019 ) : abs( mod( vTgB.z + ${f(BOARD.joist / 2)}, ${f(BOARD.joist)} ) - ${f(BOARD.joist / 2)} );
float bdR = length( vec2( bdA, bdS - ${f(BOARD.gap / 2 + 0.024)} ) ), bdP = max( bdF, bdL ), bdScrew = ( 1.0 - smoothstep( 0.0040 - 0.5 * bdP, 0.0044 + 0.5 * bdP, bdR ) ) * min( 1.0, 0.00006 / ( bdP * bdP ) );
diffuseColor.rgb *= ( 1.0 - 0.94 * bdGap ) * ( 1.0 - 0.14 * exp( - bdE * 30.0 ) ) * ( 1.0 - 0.10 * exp( - max( bdS, 0.0 ) * 160.0 ) );
diffuseColor.rgb *= 1.0 - 0.34 * exp( - bdR * bdR * 4200.0 );       // cedar goes dark round a screw
diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.075, 0.07, 0.065 ), 0.8 * bdScrew );
tgSees *= 1.0 - 0.9 * bdGap;`).replace('normal = normalize( tbn * mapN );', `normal = normalize( tbn * mapN );
{ vec3 px = dFdx( - vViewPosition ), py = dFdy( - vViewPosition ), ra = cross( py, normal ), rb = cross( normal, px ); vec3 g = ( dFdx( vTgB.x ) * ra + dFdy( vTgB.x ) * rb ) * sign( dot( px, ra ) );
  normal = normalize( normal + g / max( length( g ), 1e-9 ) * sign( vTgB.x ) * bdEase * 0.85 ); }`);
  },
};

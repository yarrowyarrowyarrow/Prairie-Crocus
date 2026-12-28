// html/scene3d/02t-laid.js — stone and brick that somebody laid (V5.12, F431).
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
//
// Which stone lies where is nobody's record and is not drawn as one: a path is of the
// size and the kind it was drawn with. Under snow, and at Stylised, they are the
// pictures they were (02g-ground.js, 02i-uprights.js).

// `each`: how far from the middle of one flag to the next; `joint`: between two; `proud`: how far over their bed they lie.
const FLAG = { each: 0.47, joint: 0.03, proud: [0.009, 0.019], edge: 0.008, most: 1000, tones: ['#b9ab93', '#a79f8e', '#c4b8a0', '#9d9585', '#b1a18d', '#aca596'] };
const COURSE = { long: 0.2, wide: 0.1 };                // a paver on its end, and beside the next
const WALL = { rows: [0.1, 0.19], long: [0.2, 0.46], gap: 0.006, most: 1100, tones: ['#9a958c', '#8b867d', '#aba596', '#7f7b74', '#a39b8b', '#918f8a', '#a08f7e'] };

GROUND_LOOK.flag_bed = { of: 'grit', vary: [0.08, 0.16, 0.1], shine: 0.01, glow: 0, cut: true, shore: true };
SURFACE_LOOK.flag_bed = Object.assign({}, SURFACE_LOOK.gravel, { base: '#847660' });
UPRIGHT_LOOK.course = { vary: [0.04, 0.12, 0.06], shine: 0.02, glow: 0, face: true };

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
  const flags = flagsIn(s.ring), look = SURFACE_LOOK.flagstone, up = _SITE_LIFT_M * (look.rank + 1) + (s.lift_m || 0), S = THINGS.told.looks.flag.m, tones = FLAG.tones.map((h) => _ldTone('flag', h)), pos = [], nor = [], uv = [], col = [], ix = [];
  if (!flags.length) return 0;
  flags.forEach((ring, f) => {
    const rng = mulberry32((Math.round(ring[0][0] * 1000) * 7919) ^ Math.round(ring[0][1] * 1000)), n = ring.length, mx = ring.reduce((a, p) => a + p[0], 0) / n, my = ring.reduce((a, p) => a + p[1], 0) / n;
    const g = groundHeightAt(mx, my, terrain) + up + FLAG.proud[0] + (FLAG.proud[1] - FLAG.proud[0]) * rng(), sx = (groundHeightAt(mx + 0.2, my, terrain) - groundHeightAt(mx - 0.2, my, terrain)) / 0.4 + (rng() - 0.5) * 0.02, sy = (groundHeightAt(mx, my + 0.2, terrain) - groundHeightAt(mx, my - 0.2, terrain)) / 0.4 + (rng() - 0.5) * 0.02;
    const tone = tones[Math.floor(rng() * tones.length)], light = 0.92 + 0.18 * rng(), a = rng() * 6.283, ca = Math.cos(a) / S, sa = Math.sin(a) / S, du = rng(), dv = rng(), v0 = pos.length / 3;
    const put = (x, y, z, nx, ny, nz, l, sees, ex, ey) => { const h = Math.hypot(nx, ny, nz), p = x - (ex || 0) * z, q = y - (ey || 0) * z; pos.push(x, g + (x - mx) * sx + (y - my) * sy + z, -y); nor.push(nx / h, nz / h, -ny / h); uv.push(p * ca - q * sa + du, p * sa + q * ca + dv); col.push(Math.min(255, tone[0] * light * l), Math.min(255, tone[1] * light * l), Math.min(255, tone[2] * light * l), 255 * sees); };
    put(mx, my, 0.002 * rng(), -sx, -sy, 1, 1.03, 1);
    const wave = [rng() * 6.28, rng() * 6.28];
    // Its face, its worn edge, its side, and what is down in the grit.
    for (const [share, inn, z, out, l, sees] of [[0.62, 0, 0.0012, 0, 1.02, 1], [1, FLAG.edge, 0, 0.3, 0.98, 0.98], [1, 0, -FLAG.edge * 0.75, 1.1, 0.84, 0.66], [1, -0.004, -0.032, 3, 0.5, 0.22]]) ring.forEach(([x, y], i) => {
      const [px, py] = ring[(i + n - 1) % n], [qx, qy] = ring[(i + 1) % n], w = Math.hypot(qx - px, qy - py) || 1, ox = (qy - py) / w, oy = -(qx - px) / w, k = share, side = (x - mx) * ox + (y - my) * oy > 0 ? 1 : -1;
      put(mx + (x - mx) * k - ox * side * inn, my + (y - my) * k - oy * side * inn, z + (k < 1 ? 0.0016 * Math.sin(i * 0.9 + wave[0]) : 0), ox * side * out - sx + 0.03 * Math.sin(i * 1.7 + wave[1]), oy * side * out - sy + 0.03 * Math.cos(i * 1.3 + wave[0]), 1, l, sees, ox * side, oy * side);       // the sheet goes on down over the edge
    });
    const turn = (() => { let t = 0; for (let i = 0; i < n; i++) { const p = ring[i], q = ring[(i + 1) % n]; t += p[0] * q[1] - q[0] * p[1]; } return t > 0; })(), tri = (p, q, r) => (turn ? ix.push(p, q, r) : ix.push(p, r, q));
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; tri(v0, v0 + 1 + i, v0 + 1 + j); for (let k = 0; k < 3; k++) { const o = v0 + 1 + k * n; tri(o + i, o + n + i, o + j); tri(o + j, o + n + i, o + n + j); } }
  });
  const geo = new THREE.BufferGeometry(), v = pos.length / 3;
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(col), 4, true)); geo.setAttribute('aDry', new THREE.BufferAttribute(new Uint8Array(v), 1, true)); geo.setIndex(ix);
  const mesh = new THREE.Mesh(geo, thingMat('flag'));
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
  const up = _SITE_LIFT_M * (SURFACE_LOOK.pavers.rank + 1) + (s.lift_m || 0) + 0.004, pos = [], nor = [], face = [], tan = [], ix = [];
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n, [dx, dy, l] = way[i], a = P[i], b = P[j], c = inn[j], d = inn[i], from = (d[0] - a[0]) * dx + (d[1] - a[1]) * dy, to = (c[0] - a[0]) * dx + (c[1] - a[1]) * dy;
    if (l < 0.02 || to <= from) continue;
    const many = Math.max(1, Math.round(l / COURSE.wide)), k = many * COURSE.wide / l, cuts = Math.max(1, Math.ceil(l / 0.8)), col = (i % 6) * W;
    const put = (x, y, u, v) => { pos.push(x, groundHeightAt(x, y, terrain) + up, -y); nor.push(0, 1, 0); face.push(col + 0.001 + u * 0.99, v * k + i * 0.3, 0.02, 0); tan.push(-dy, 0, -dx); };
    for (let q = 0; q <= cuts; q++) { const t = q / cuts, o = l * t, e = from + (to - from) * t; put(a[0] + dx * o, a[1] + dy * o, 0, o); put(a[0] + dx * e - dy * W, a[1] + dy * e + dx * W, W, e); if (q) { const z = pos.length / 3 - 4; ix.push(z, z + 2, z + 1, z + 1, z + 2, z + 3); } }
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
  return set.length && walls.reduce((n, [p, h]) => n + p.slice(1).reduce((l, q, i) => l + Math.hypot(q[0] - p[i][0], q[1] - p[i][1]), 0) * h / (0.145 * 0.33), 0) <= WALL.most ? set : null;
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
      let up = -0.012, was = [];
      rows.forEach((r, k) => {
        const high = r * (h + 0.012) / sum, a = -reach(k, 0), b = l + reach(k, 1), cuts = [a];
        while (cuts[cuts.length - 1] < b - WALL.long[0] * 0.75) { let c = 0; for (let q = 0; q < 5; q++) { c = cuts[cuts.length - 1] + _gdBetween(rng, WALL.long); if (!was.some((p) => Math.abs(p - c) < 0.05)) break; } cuts.push(c); }
        const f = (b - a) / (cuts[cuts.length - 1] - a); was = cuts.map((c) => a + (c - a) * f);
        for (let c = 0; c + 1 < was.length; c++) { const long = was[c + 1] - was[c] - WALL.gap, part = set[Math.floor(rng() * set.length)]; if (long > 0.03) put(part, (was[c] + was[c + 1]) / 2, up + high / 2, long / 0.34, (high - WALL.gap) / 0.145, w / 0.2 * (0.96 + 0.07 * rng()), _ldLit(tones[Math.floor(rng() * tones.length)], 0.84 + 0.26 * rng()), (rng() - 0.5) * 0.014, rng() < 0.5, (rng() - 0.5) * 0.024); }
        up += high;
      });
    }
  }
  return all;
}

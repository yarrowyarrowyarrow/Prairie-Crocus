// html/scene3d/02g-ground.js — what the ground is made of (V4.81, F393).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// The owner asked for the lawn, the beds and the road (23 December 2026). Each
// was a picture 256 texels wide laid over five metres: two centimetres a texel,
// where somebody standing sees two millimetres. Looking down at a photographed
// lawn, light and dark blades differ by a fifth; in the viewer they differed by
// a hundredth, and a road was the same pale beige as the empty ground round it.
//
// So a square of each ground is BUILT, once, out of what it is made of: blades
// of grass, crumbs of soil, chips of bark, stones. It is photographed from
// straight above, and what is kept is three things for every millimetre: its
// colour, which way it faces, and how high it stands. 02h-groundlook.js lights
// the ground by them. Nothing built here is ever in the scene: it is still
// texture and never geometry (V2.29: grass tufts among the plants muddled what
// was planted with what was not).
//
//   groundSquare(kind)   {map, face, mean, size, deep} for a row of GROUND_OF,
//                        built when first asked for and kept for the session;
//                        null where no picture could be taken, and the caller
//                        keeps the painted look.
//
// In three parts since V4.86 (F396), so that a yard need not wait for them:
// groundBuilt is arithmetic, groundPictured the page's, groundRead arithmetic
// again, and a background thread does the first and the last (28gc-aheadground.js).
//
// Lengths are metres. A square's corner is (0, 0), x is east, y is north, z is
// up, and what crosses one side comes back in at the other.

// ── what each is made of ────────────────────────────────────────────────────
// `size` the square's side, `px` its picture's, `deep` from its lowest place to
// its highest, `through` the share of sunlight a blade lets by. Colours are
// what the thing itself is, before any light: the measured photographs are in
// the plan (docs/plans/V4.81-lawn-beds-and-road.md).
const GROUND_OF = {
  lawn: { make: 'grass', size: 1.0, px: 1024, deep: 0.05, through: 0.45, blades: 19000,
          long: [0.04, 0.085], wide: [0.0018, 0.0042], lean: [0.05, 0.75], bend: [0.35, 1.5], cut: 0.049,
          low: '#66764a', high: ['#7a9c5c', '#668f55', '#8aa763', '#588653', '#93aa6b', '#5d895d'], straw: 0.05, thatch: 2600 },
  // Waking in April: last year's blades, bleached, the new ones just showing.
  lawn_asleep: { make: 'grass', size: 1.0, px: 1024, deep: 0.045, through: 0.3, blades: 17000,
          long: [0.035, 0.08], wide: [0.0016, 0.0036], lean: [0.35, 1.15], bend: [0.3, 1.1], cut: 0.045,
          low: '#80775b', high: ['#aea484', '#a0977a', '#bab196', '#8d9b68', '#7f9059'], straw: 0.42, thatch: 5200 },
  // What the plants of a meadow stand in: grass nobody mows, last year's under it.
  meadow: { make: 'grass', size: 1.2, px: 1024, deep: 0.11, through: 0.4, blades: 19000,
          long: [0.06, 0.19], wide: [0.0014, 0.0034], lean: [0.1, 1.0], bend: [0.5, 1.9], cut: 0.108,
          low: '#66704c', high: ['#7f9160', '#8c9668', '#6f8a58', '#a09a6c', '#7a8c5e'], straw: 0.12, thatch: 3600 },
  // Grass over the edge of what is not grass: a strip a metre long, from 6 cm in the lawn to 14 cm past it.
  lawn_edge: { make: 'fringe', like: 'lawn', size: 1.0, px: 1024, from: -0.06, tall: 0.2, tpx: 208, deep: 0.06, through: 0.45, blades: 2300 },
  lawn_asleep_edge: { make: 'fringe', like: 'lawn_asleep', size: 1.0, px: 1024, from: -0.06, tall: 0.2, tpx: 208, deep: 0.06, through: 0.3, blades: 2000 },
  bed: { make: 'soil', size: 1.2, px: 1024, deep: 0.074, clods: 420, lumps: 46, base: '#665a50',
         tones: ['#6d6157', '#645850', '#776b61', '#5f5349', '#74675a'], stones: 9, bits: 170, waves: 0.03, damp: 0.66, heap: [500, 200, 80] },
  mulch: { make: 'chips', size: 1.0, px: 1024, deep: 0.045, chips: 7600, long: [0.01, 0.062], wide: [0.004, 0.017],
           base: '#483629', tones: ['#8a664a', '#9c7759', '#76533a', '#ab8768', '#61432f', '#b69679', '#826450', '#986f4c', '#a2968a', '#8c8276', '#5a3f2e'], heap: [260, 110, 50] },
  road: { make: 'asphalt', size: 1.2, px: 1024, deep: 0.004, stones: 15000, base: '#6b6b6d',
          tones: ['#9a9893', '#aeaba4', '#858587', '#a39d96', '#bcb8b0', '#777678', '#938c84'] },
  // What paths and patios are laid with. The stones' colours are 02d-kinds.js's.
  flagstone: { make: 'slabs', lay: 'flags', size: 2.0, px: 1024, deep: 0.03, joint: 0.013, edge: 0.006, askew: 0.02, fill: '#8f8573', heap: [560, 240, 110], grain: 5,
               tones: ['#b9ab93', '#a79f8e', '#c4b8a0', '#9d9585'] },
  pavers: { make: 'slabs', lay: 'bond', size: 1.2, px: 1024, deep: 0.02, joint: 0.0029, edge: 0.0085, dirt: 0.62, askew: 0.024, tone: 0.16, fill: '#7d705c', heap: [560, 240, 110], grain: 4.7,
            tones: ['#a3958a', '#978a7f', '#b0a294', '#a08c7e', '#938880'] },
  // Pavers side by side, for a patio's edge, and the crushed stone a path's flags are bedded in (V5.12, 02t-laid.js).
  course: { make: 'slabs', lay: 'soldier', size: 1.2, px: 1024, deep: 0.02, joint: 0.0029, edge: 0.0085, dirt: 0.62, askew: 0.024, tone: 0.16, fill: '#7d705c', heap: [560, 240, 110], grain: 4.7,
            tones: ['#a3958a', '#978a7f', '#b0a294', '#a08c7e', '#938880'] },
  grit: { make: 'gravel', size: 0.8, px: 1024, deep: 0.016, stones: 6400, radii: [0.0018, 0.0056], base: '#847660', heap: [190, 120, 74],
          tones: ['#a69a84', '#93866f', '#7f735e', '#b6aa94', '#6f6452', '#9c8e76'] },
  // Cedar a few summers old: gone towards grey, a gap between two, two screws to a joist.
  deck: { make: 'slabs', lay: 'boards', size: 2.8, px: 1024, deep: 0.02, joint: 0.0042, edge: 0.004, askew: 0.006, tone: 0.075, fill: '#1d1813', heap: [300, 120, 60], grain: 2.4,
          tones: ['#a08a72', '#99836c', '#a68f77', '#937e69'], screws: 0.4 },
  gravel: { make: 'gravel', size: 1.2, px: 1024, deep: 0.03, stones: 3600, base: '#a59678', heap: [190, 120, 74],
            tones: ['#cbbd9f', '#b3a385', '#9a8a6e', '#d9cdb3', '#857660', '#bfae8e'] },
  stepping_stones: { make: 'stepping', size: 1.6, px: 1024, deep: 0.03, askew: 0.02, tones: ['#aaa498', '#b8b0a1'], through: 0.2 },
  // Settled snow: soft heaps a hand wide, clots shaken off the twigs, grains.
  snow: { make: 'snow', size: 1.6, px: 1024, deep: 0.034, through: 0.62, base: '#eef1f4', clots: 90, bits: 46 },
  sidewalk: { make: 'concrete', size: 1.2, px: 1024, deep: 0.003, stones: 5200, base: '#aaa79e',
              tones: ['#b9b6ad', '#9d9a92', '#c3c0b7', '#938f86'] },
};

// ── a square's pen ──────────────────────────────────────────────────────────

function _gdRgb(hex) {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255];
}

// Corners and triangles, growing as they come. A corner is where it is, which
// way it faces, its colour, and `grain`: how far along and across its own piece
// it lies and how strongly the piece's fibres show.
function groundPen(size, room) {
  const P = { size, strip: false, n: 0, t: 0, grain: [0, 0, 0], pos: new Float32Array(room * 3), nor: new Float32Array(room * 3),
              col: new Float32Array(room * 3), gra: new Float32Array(room * 3), idx: new Uint32Array(room * 4) };
  const grown = (k) => { const a = new P[k].constructor(P[k].length * 2); a.set(P[k]); P[k] = a; };
  P.at = (x, y, z, nx, ny, nz, c, light, along, across) => {
    if ((P.n + 1) * 3 > P.pos.length) ['pos', 'nor', 'col', 'gra'].forEach(grown);
    const i = P.n * 3;
    P.pos[i] = x; P.pos[i + 1] = y; P.pos[i + 2] = z;
    P.nor[i] = nx; P.nor[i + 1] = ny; P.nor[i + 2] = nz;
    P.col[i] = c[0] * light; P.col[i + 1] = c[1] * light; P.col[i + 2] = c[2] * light;
    P.gra[i] = along || 0; P.gra[i + 1] = across || 0; P.gra[i + 2] = P.grain[2];
    return P.n++;
  };
  P.tri = (a, b, c) => { if (P.t + 3 > P.idx.length) grown('idx'); P.idx[P.t++] = a; P.idx[P.t++] = b; P.idx[P.t++] = c; };
  // What was drawn since corner `n0` and index `t0`, once more on the far side
  // of every edge it crosses: `x`, `y` its middle and `reach` its size.
  P.wrap = (n0, t0, x, y, reach) => {
    const S = size, xs = x < reach ? [0, S] : x > S - reach ? [0, -S] : [0], ys = P.strip ? [0] : y < reach ? [0, S] : y > S - reach ? [0, -S] : [0], n1 = P.n, t1 = P.t;
    for (const ox of xs) for (const oy of ys) {
      if (!ox && !oy) continue;
      const by = P.n - n0;
      for (let i = n0; i < n1; i++) {
        const k = i * 3, j = P.at(P.pos[k] + ox, P.pos[k + 1] + oy, P.pos[k + 2], P.nor[k], P.nor[k + 1], P.nor[k + 2], [P.col[k], P.col[k + 1], P.col[k + 2]], 1) * 3;
        P.gra[j] = P.gra[k]; P.gra[j + 1] = P.gra[k + 1]; P.gra[j + 2] = P.gra[k + 2];
      }
      for (let i = t0; i < t1; i += 3) P.tri(P.idx[i] + by, P.idx[i + 1] + by, P.idx[i + 2] + by);
    }
  };
  P.arrays = () => ({ position: P.pos.slice(0, P.n * 3), normal: P.nor.slice(0, P.n * 3), aCol: P.col.slice(0, P.n * 3), aGrain: P.gra.slice(0, P.n * 3), index: P.idx.slice(0, P.t) });
  return P;
}

// A slow rise and fall over the square, the same at both sides: 0 to 1.
function groundWave(seed, cells) {
  const rng = mulberry32(seed), g = Float32Array.from({ length: cells * cells }, () => rng());
  return (u, v) => {
    const x = (u - Math.floor(u)) * cells, y = (v - Math.floor(v)) * cells, i = Math.floor(x), j = Math.floor(y);
    let fx = x - i, fy = y - j; fx *= fx * (3 - 2 * fx); fy *= fy * (3 - 2 * fy);
    const i1 = (i + 1) % cells, j1 = (j + 1) % cells, a = g[j % cells * cells + i % cells], b = g[j % cells * cells + i1], c = g[j1 * cells + i % cells], d = g[j1 * cells + i1];
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy;
  };
}

// ── the pieces ──────────────────────────────────────────────────────────────

// A blade: it leaves the ground `lean` from upright, bends over as it goes, and
// is channelled along its middle. A mower took off what stood over `cut`.
function _gdBlade(P, x, y, z, az, len, half, lean, bend, cut, low, high, light, roll) {
  const c = Math.cos(az), s = Math.sin(az), SEG = 4, n0 = P.n, t0 = P.t;
  let r = 0, a = lean, was = -1; const col = [0, 0, 0];
  for (let k = 0; k <= SEG; k++) {
    const t = k / SEG, ca = Math.cos(a), sa = Math.sin(a), w = half * (t < 0.75 ? 1 : 1 - (t - 0.75) * 3.4);
    // Its upper face, rolled a little about its own length.
    let nx = -ca * c, ny = -ca * s, nz = sa;
    nx += -s * roll; ny += c * roll;
    const px = x + r * c, py = y + r * s, green = Math.min(1, t * 1.7);
    col[0] = low[0] + (high[0] - low[0]) * green; col[1] = low[1] + (high[1] - low[1]) * green; col[2] = low[2] + (high[2] - low[2]) * green;
    const f = 0.42, i = P.at(px - s * w, py + c * w, z, nx + s * f, ny - c * f, nz, col, light, t, -1);
    P.at(px, py, z - half * 0.35, nx, ny, nz, col, light * 0.94, t, 0);
    P.at(px + s * w, py - c * w, z, nx - s * f, ny + c * f, nz, col, light, t, 1);
    if (was >= 0) for (const q of [0, 1]) { P.tri(was + q, was + q + 1, i + q); P.tri(was + q + 1, i + q + 1, i + q); }
    was = i;
    if (z >= cut) break;                                        // mown: it ends square
    const st = len / SEG, up = Math.min(ca * st, cut - z + 1e-6); z += up; r += sa * st * (ca * st > 1e-6 ? Math.min(1, up / Math.max(1e-6, ca * st)) : 1); a = Math.min(1.75, a + bend / SEG);
    if (z < 0.002) z = 0.002;
  }
  P.wrap(n0, t0, x, y, len + half);
}

// Something thin lying on the ground: a straw, a rootlet, a needle.
function _gdStraw(P, x, y, z, az, len, half, tilt, curl, col, light) {
  const n0 = P.n, t0 = P.t, SEG = 3; let px = x, py = y, a = az, was = -1;
  for (let k = 0; k <= SEG; k++) {
    const c = Math.cos(a), s = Math.sin(a), w = half * (k === 0 || k === SEG ? 0.6 : 1), i = P.at(px - s * w, py + c * w, z, -s * 0.7, c * 0.7, 0.7, col, light, k / SEG, -1);
    P.at(px + s * w, py - c * w, z, s * 0.7, -c * 0.7, 0.7, col, light, k / SEG, 1);
    if (was >= 0) { P.tri(was, was + 1, i); P.tri(was + 1, i + 1, i); }
    was = i; px += c * len / SEG; py += s * len / SEG; z += tilt * len / SEG; a += curl;
  }
  P.wrap(n0, t0, x, y, len + half);
}

// A lump with a rounded top: a crumb of soil, a pebble. `n` round it.
function _gdLump(P, x, y, z, r, flat, col, light, rng, n) {
  const n0 = P.n, t0 = P.t, turn = rng() * 6.28, squash = 0.6 + rng() * 0.6, tx = (rng() - 0.5) * 1.1, ty = (rng() - 0.5) * 1.1;
  const S = P.size, top = P.at(x, y, z + r * flat, tx, ty, 1, col, light, x / S, y / S), ring = [];
  for (let k = 0; k < n; k++) {
    const a = turn + k / n * Math.PI * 2, rr = r * (0.62 + rng() * 0.62), c = Math.cos(a), s = Math.sin(a) * squash;
    ring.push(P.at(x + c * rr * 0.72, y + s * rr * 0.72, z + r * flat * (0.55 + rng() * 0.25), c * 0.75 + tx, s * 0.75 + ty, 0.62, col, light * (0.9 + rng() * 0.2), (x + c * rr * 0.72) / S, (y + s * rr * 0.72) / S));
    ring.push(P.at(x + c * rr, y + s * rr, z - r * 0.25, c, s, 0.12, col, light * 0.8, (x + c * rr) / S, (y + s * rr) / S));
  }
  for (let k = 0; k < n; k++) {
    const a = ring[k * 2], b = ring[(k * 2 + 2) % (2 * n)], a2 = ring[k * 2 + 1], b2 = ring[(k * 2 + 3) % (2 * n)];
    P.tri(top, a, b); P.tri(a, a2, b); P.tri(a2, b2, b);
  }
  P.wrap(n0, t0, x, y, r * 1.3);
}

// A broken stone: a flat top a little askew, and its sides cut each its own way.
function _gdStone(P, x, y, z, r, tall, askew, col, light, rng, n) {
  const n0 = P.n, t0 = P.t, turn = rng() * 6.28, sq = 0.65 + rng() * 0.5, tx = (rng() - 0.5) * askew, ty = (rng() - 0.5) * askew, q = [];
  for (let k = 0; k < n; k++) {
    const a = turn + (k + (rng() - 0.5) * 0.6) / n * Math.PI * 2, rr = r * (0.78 + rng() * 0.4);
    q.push([Math.cos(a) * rr, Math.sin(a) * rr * sq]);
  }
  const lid = q.map(([dx, dy]) => P.at(x + dx * 0.74, y + dy * 0.74, z + tall - (dx * tx + dy * ty), tx, ty, 1, col, light, dx / r, dy / r));
  for (let k = 1; k + 1 < n; k++) P.tri(lid[0], lid[k], lid[k + 1]);
  for (let k = 0; k < n; k++) {
    const [ax, ay] = q[k], [bx, by] = q[(k + 1) % n], mx = ax + bx, my = ay + by, m = Math.hypot(mx, my) || 1, l2 = light * (0.86 + rng() * 0.2);
    const i = P.at(x + ax * 0.74, y + ay * 0.74, z + tall - (ax * tx + ay * ty), mx / m, my / m, 0.5, col, l2, ax / r, ay / r);
    P.at(x + bx * 0.74, y + by * 0.74, z + tall - (bx * tx + by * ty), mx / m, my / m, 0.5, col, l2, bx / r, by / r);
    P.at(x + ax, y + ay, z, mx / m, my / m, 0.5, col, l2 * 0.85, ax / r, ay / r); P.at(x + bx, y + by, z, mx / m, my / m, 0.5, col, l2 * 0.85, bx / r, by / r);
    P.tri(i, i + 2, i + 1); P.tri(i + 1, i + 2, i + 3);
  }
  P.wrap(n0, t0, x, y, r * 1.3);
}

// A chip of wood or bark: a splinter with ragged ends, its fibres along it.
function _gdChip(P, x, y, z, az, len, half, thick, tx, ty, col, light, rng) {
  const n0 = P.n, t0 = P.t, c = Math.cos(az), s = Math.sin(az), h = len / 2, cup = (rng() - 0.5) * 0.5;
  const end = () => 0.72 + rng() * 0.3, out = [[-h * end(), -half * 0.7], [-h * end(), half * 0.75], [-h * 0.45, half], [h * 0.4, half * (0.8 + rng() * 0.25)], [h * end(), half * 0.7], [h * end(), -half * 0.6], [h * 0.45, -half], [-h * 0.4, -half * (0.8 + rng() * 0.25)]];
  const put = ([a, b], dz, nx, ny, nz, l) => { const wx = a * c - b * s, wy = a * s + b * c; return P.at(x + wx, y + wy, z + dz - (wx * tx + wy * ty), nx, ny, nz, col, l, a, b); };
  const lid = out.map((p) => { const k = p[1] / half * cup; return put(p, thick, tx - s * k, ty + c * k, 1, light); });
  for (const [a, b, d] of [[0, 2, 1], [0, 7, 2], [7, 3, 2], [7, 6, 3], [6, 4, 3], [6, 5, 4]]) P.tri(lid[a], lid[b], lid[d]);
  for (let k = 0; k < 8; k++) {
    const p = out[k], q = out[(k + 1) % 8], ex = q[0] - p[0], ey = q[1] - p[1], m = Math.hypot(ex, ey) || 1, a = -ey / m, b = ex / m, nx = -(a * c - b * s), ny = -(a * s + b * c);
    const i = put(p, thick, nx, ny, 0.25, light * 0.72); put(q, thick, nx, ny, 0.25, light * 0.72); put(p, -thick, nx, ny, 0.1, light * 0.45); put(q, -thick, nx, ny, 0.1, light * 0.45);
    P.tri(i, i + 2, i + 1); P.tri(i + 1, i + 2, i + 3);
  }
  P.wrap(n0, t0, x, y, len);
}

// Something flat laid down: `ring` its outline, `edge` how far in its worn rim
// runs, tipped a little by (tx, ty) about its middle.
function _gdSlab(P, ring, z, edge, tx, ty, col, light, along, dirt) {
  const n0 = P.n, t0 = P.t, n = ring.length, mx = ring.reduce((s, p) => s + p[0], 0) / n, my = ring.reduce((s, p) => s + p[1], 0) / n;
  const c = Math.cos(along || 0), s = Math.sin(along || 0), h = (x, y) => z - (x - mx) * tx - (y - my) * ty; let far = 0;
  const put = (x, y, dz, nx, ny, nz, l) => P.at(x, y, h(x, y) + dz, nx, ny, nz, col, l, (x - mx) * c + (y - my) * s + mx, (y - my) * c - (x - mx) * s + my);
  const mid = put(mx, my, 0, tx, ty, 1, light), lid = [], rim = [];
  ring.forEach(([x, y], i) => {
    const [px, py] = ring[(i + n - 1) % n], [qx, qy] = ring[(i + 1) % n], l = Math.hypot(qx - px, qy - py) || 1, ox = (qy - py) / l, oy = -(qx - px) / l;
    far = Math.max(far, Math.hypot(x - mx, y - my));
    lid.push(put(x - ox * edge, y - oy * edge, 0, tx + ox * 0.18, ty + oy * 0.18, 1, light));
    rim.push(put(x, y, -edge * 0.8, ox, oy, 0.8, light * (dirt || 0.86)));
  });
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; P.tri(mid, lid[i], lid[j]); P.tri(lid[i], rim[i], lid[j]); P.tri(rim[i], rim[j], lid[j]); }
  P.wrap(n0, t0, mx, my, far);
}

// The bottom of it all, rising and falling by `z(u, v)`, dark where it lies low.
function _gdFloor(P, cells, z, col, light) {
  const S = P.size, n0 = P.n, e = 1 / cells;
  for (let j = 0; j <= cells; j++) for (let i = 0; i <= cells; i++) {
    const u = i * e, v = j * e, h = z(u, v), nx = (z(u - e, v) - z(u + e, v)) / (2 * e * S), ny = (z(u, v - e) - z(u, v + e)) / (2 * e * S);
    P.at(u * S, v * S, h, nx, ny, 1, col, light(h), u, v);
  }
  for (let j = 0; j < cells; j++) for (let i = 0; i < cells; i++) {
    const a = n0 + j * (cells + 1) + i, b = a + cells + 1;
    P.tri(a, a + 1, b); P.tri(a + 1, b + 1, b);
  }
}

// ── each ground, built ──────────────────────────────────────────────────────
// Even over the square, or its middle would show as a grid across the yard: what
// changes slowly is laid over it when it is lit (02h-groundlook.js).

const _gdBetween = (rng, [a, b]) => a + (b - a) * rng();
// The i-th of n places, one to a cell of a grid, shaken within it.
function _gdPlace(i, side, S, rng) { return [((i % side) + rng()) / side * S, (Math.floor(i / side) + rng()) / side * S]; }

// Where the two stepping stones of a square have their middles, in squares.
const GROUND_STONES = [[0.27, 0.3], [0.73, 0.78]];

const GROUND_MAKE = {
  grass: (P, of, rng) => {
    const S = of.size, low = _gdRgb(of.low), high = of.high.map(_gdRgb), straw = [_gdRgb('#b8ab78'), _gdRgb('#9b9060')], soil = _gdRgb('#3d3222');
    _gdFloor(P, 24, () => 0, soil, () => 0.8);
    P.grain = [0, 0, 0.35];
    // What lies among the stems: last year's blades and clippings.
    for (let i = 0; i < of.thatch; i++)
      _gdStraw(P, rng() * S, rng() * S, 0.003 + rng() * of.deep * 0.35, rng() * 6.28, 0.012 + rng() * 0.035, 0.0007 + rng() * 0.0011, (rng() - 0.3) * 0.25, (rng() - 0.5) * 0.5, straw[i % 2], 0.5 + rng() * 0.4);
    const side = Math.round(Math.sqrt(of.blades)), tuft = groundWave(77, 13);
    for (let i = 0; i < side * side; i++) {
      const [x, y] = _gdPlace(i, side, S, rng), dry = rng() < of.straw, light = 0.82 + rng() * 0.36;
      // Blades of one shoot lean together: a lawn is tufts, not a brush.
      const az = (tuft(x / S, y / S) * 2 + (rng() - 0.5) * 1.3) * Math.PI * 2;
      _gdBlade(P, x, y, 0.003, az, _gdBetween(rng, of.long), _gdBetween(rng, of.wide) / 2, _gdBetween(rng, of.lean), _gdBetween(rng, of.bend), of.cut * (0.86 + rng() * 0.14),
               dry ? straw[1] : low, dry ? straw[i % 2] : high[Math.floor(rng() * high.length)], light, (rng() - 0.5) * 0.9);
    }
  },
  // Longer than a mower leaves it, rooted along a line that wanders, and leaning
  // out over what it borders. Nothing behind it: it lies over the lawn it grew from.
  fringe: (P, of, rng) => {
    const S = of.size, as = GROUND_OF[of.like], low = _gdRgb(as.low), high = as.high.map(_gdRgb), straw = _gdRgb('#a08c58'), a = groundWave(81, 5), b = groundWave(82, 17);
    P.strip = true; P.grain = [0, 0, 0.35];
    for (let i = 0; i < of.blades; i++) {
      const x = rng() * S, line = 0.026 * (a(x / S, 0.3) - 0.5) + 0.018 * (b(x / S, 0.7) - 0.5), y = line - 0.062 * Math.pow(rng(), 1.25), dry = rng() < as.straw, out = rng() < 0.62;
      const az = out ? Math.PI / 2 + (rng() - 0.5) * 2.1 : rng() * 6.28, len = 0.045 + rng() * 0.05;
      _gdBlade(P, x, y, 0.004, az, len, _gdBetween(rng, as.wide) / 2, 0.25 + rng() * 0.75, 0.5 + rng() * 1.2, of.deep * 0.96, dry ? straw : low, dry ? straw : high[Math.floor(rng() * high.length)], 0.82 + rng() * 0.36, (rng() - 0.5) * 0.9);
    }
  },
  soil: (P, of, rng) => {
    const S = of.size, tones = of.tones.map(_gdRgb), a = groundWave(5, 5), b = groundWave(6, 14), w = of.waves;
    const z = (u, v) => w * (0.62 * a(u, v) + 0.38 * b(u, v));
    // What stands up dries out and goes pale, and a hollow stays damp and dark.
    const dry = (h) => of.damp + (1.28 - of.damp) * Math.min(1, Math.max(0, h / w));
    P.grain = [0, 0, 3];                                        // crumbs, all over
    _gdFloor(P, 96, z, _gdRgb(of.base), dry);
    P.grain = [0, 0, 4];                                        // the same crumbs, held together
    // Clods, many small and few large, as anything that breaks; and those a rake goes over, that can be told from the path.
    for (let i = 0; i < of.clods; i++) {
      const x = rng() * S, y = rng() * S, r = 0.004 + 0.022 * Math.pow(rng(), 3.0), h = z(x / S, y / S);
      _gdLump(P, x, y, h + r * 0.1, r, 0.4 + rng() * 0.4, tones[Math.floor(rng() * tones.length)], (0.9 + rng() * 0.25) * dry(h + r), rng, 7);
    }
    for (let i = 0; i < of.lumps; i++) {
      const x = rng() * S, y = rng() * S, r = 0.013 + 0.024 * Math.pow(rng(), 1.8), h = z(x / S, y / S), col = _gdRgb(i % 3 ? of.base : of.tones[3]), light = 0.82 + rng() * 0.3;
      // Broken, not round: a few pieces that hold together, none of them in the middle.
      for (let k = 3 + Math.floor(rng() * 3), a = rng() * 6.28; k > 0; k--, a += 1.1 + rng() * 1.6) { const q = r * (0.42 + rng() * 0.38), far = r * (0.25 + rng() * 0.5); _gdLump(P, x + Math.cos(a) * far, y + Math.sin(a) * far, h + r * (rng() * 0.4 - 0.05), q, 0.55 + rng() * 0.5, col, light * (0.9 + rng() * 0.2), rng, 7); }
    }
    P.grain = [0, 0, 1];
    const straw = [_gdRgb('#a8946a'), _gdRgb('#7d6847'), _gdRgb('#5b4732')], stone = [_gdRgb('#867e73'), _gdRgb('#776d60'), _gdRgb('#968d80')];
    for (let i = 0; i < of.stones; i++) { const x = rng() * S, y = rng() * S, r = 0.003 + rng() * rng() * 0.012; _gdLump(P, x, y, z(x / S, y / S) + 0.003, r, 0.6, stone[i % 3], 0.8 + rng() * 0.3, rng, 9); }
    for (let i = 0; i < of.bits; i++) { const x = rng() * S, y = rng() * S; _gdStraw(P, x, y, z(x / S, y / S) + 0.006 + rng() * 0.005, rng() * 6.28, 0.008 + rng() * rng() * 0.05, 0.0005 + rng() * 0.0011, 0, (rng() - 0.5) * 0.7, straw[i % 3], 0.7 + rng() * 0.4); }
  },
  chips: (P, of, rng) => {
    const S = of.size, tones = of.tones.map(_gdRgb), side = Math.ceil(Math.sqrt(of.chips / 6)), n = side * side * 6;
    P.grain = [0, 0, 3];
    _gdFloor(P, 16, () => 0, _gdRgb(of.base), () => 0.8);
    P.grain = [0, 0, 2];                                        // fibres
    for (let i = 0; i < n; i++) {
      // Shreds and crumbs of it lie under, the long pieces on top.
      // And here and there a piece the shredder let by, three fingers long and two wide.
      const [x, y] = _gdPlace(i % (side * side), side, S, rng), up = i / n, big = 0.35 + 0.65 * Math.pow(rng(), 1.6) * (0.4 + 0.6 * up), slab = up > 0.9 && rng() < 0.16;
      const len = slab ? of.long[1] * (0.75 + 0.75 * rng()) : of.long[0] + (of.long[1] - of.long[0]) * big * rng() + 0.004, half = slab ? of.wide[1] * (0.5 + 0.45 * rng()) : Math.min(len * 0.3, _gdBetween(rng, of.wide) / 2 * (0.5 + big * 0.7));
      _gdChip(P, x, y, 0.004 + up * of.deep * 0.66, rng() * 6.28, len, half, 0.0008 + rng() * 0.0022, (rng() - 0.5) * 0.8, (rng() - 0.5) * 0.8, tones[Math.floor(rng() * tones.length)], 0.66 + rng() * 0.6, rng);
    }
  },
  // Stones, pavers or boards, side by side, and what lies in the joints.
  slabs: (P, of, rng) => {
    const S = of.size, tones = of.tones.map(_gdRgb), tilt = () => (rng() - 0.5) * 2 * of.askew;
    P.grain = [0, 0, 3]; _gdFloor(P, 8, () => (of.lay === 'boards' ? 0 : of.deep * 0.45), _gdRgb(of.fill), () => 1);
    P.grain = [0, 0, of.grain];
    const lay = (ring, along) => _gdSlab(P, ring, of.deep * 0.82, of.edge, tilt(), tilt(), tones[Math.floor(rng() * tones.length)], 1 + (rng() - 0.5) * (of.tone || 0.24), along, of.dirt);
    if (of.lay === 'flags') {
      // Each its own shape: a lattice shaken out of square, every corner worn round.
      const n = 4, c = S / n, k = Array.from({ length: n * n }, () => [(rng() - 0.5) * c * 0.5, (rng() - 0.5) * c * 0.5]), at = (i, j) => { const q = k[(i % n) * n + j % n]; return [i * c + q[0], j * c + q[1]]; };
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
        const q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)], ring = [];
        // In from each side by half a joint, along both the sides that meet there.
        const inn = q.map(([x, y], v) => { const a = q[(v + 3) % 4], b = q[(v + 1) % 4], la = Math.hypot(a[0] - x, a[1] - y), lb = Math.hypot(b[0] - x, b[1] - y), ux = (a[0] - x) / la, uy = (a[1] - y) / la, wx = (b[0] - x) / lb, wy = (b[1] - y) / lb, sin = Math.max(0.4, Math.abs(ux * wy - uy * wx)); return [x + (ux + wx) * of.joint / sin, y + (uy + wy) * of.joint / sin]; });
        for (let v = 0; v < 4; v++) {
          const [x0, y0] = inn[v], [x1, y1] = inn[(v + 1) % 4], l = Math.hypot(x1 - x0, y1 - y0), r = 0.03 + rng() * 0.04, nx = -(y1 - y0) / l, ny = (x1 - x0) / l;
          for (const t of [r / l * 0.3, r / l, 0.27, 0.5, 0.73, 1 - r / l, 1 - r / l * 0.3]) { const d = t < 0.1 || t > 0.9 ? (t < 0.05 || t > 0.95 ? r * 0.28 : 0) : rng() * 0.008; ring.push([x0 + (x1 - x0) * t + nx * d, y0 + (y1 - y0) * t + ny * d]); }
        }
        lay(ring, rng() * 0.4);
      }
    } else if (of.lay === 'bond') {
      const rows = 12, per = 6, h = S / rows, w = S / per, j = of.joint;
      for (let r = 0; r < rows; r++) for (let b = 0; b < per; b++) { const x = b * w + (r % 2) * w / 2 + (rng() - 0.5) * 0.002, y = r * h + (rng() - 0.5) * 0.002; lay([[x + j, y + j], [x + w - j, y + j], [x + w - j, y + h - j], [x + j, y + h - j]], 0); }
    } else if (of.lay === 'soldier') {
      const rows = 12, per = 6, h = S / rows, w = S / per, j = of.joint;
      for (let r = 0; r < rows; r++) for (let b = 0; b < per; b++) { const x = b * w, y = r * h + (rng() - 0.5) * 0.002; lay([[x + j, y + j], [x + w - j, y + j], [x + w - j, y + h - j], [x + j, y + h - j]], 0); }
    } else {
      const n = 20, w = S / n, j = of.joint;
      for (let b = 0; b < n; b++) { const cut = rng() * S; lay([[b * w + j, cut + 0.002], [b * w + w - j, cut + 0.002], [b * w + w - j, cut + S - 0.002], [b * w + j, cut + S - 0.002]], Math.PI / 2); }
      const steel = _gdRgb('#4a4541'); P.grain = [0, 0, 0];
      for (let b = 0; of.screws && b < n; b++) for (let k = 0; k < Math.round(S / of.screws); k++) for (const t of [0.24, 0.76]) _gdLump(P, (b + t) * w + (rng() - 0.5) * 0.005, k * of.screws + 0.1 + (rng() - 0.5) * 0.006, of.deep * 0.8, 0.0045, 0.15, steel, 0.8, rng, 7);
    }
  },
  // Stones let into a lawn, two to a square: only they are drawn, and the lawn shows.
  stepping: (P, of, rng) => {
    P.grain = [0, 0, 5];
    for (const [fx, fy] of GROUND_STONES) {
      const turn = rng() * 3, a = of.size * 0.18, b = of.size * 0.135, ring = Array.from({ length: 22 }, (_, i) => { const t = i / 22 * Math.PI * 2, r = 1 + (rng() - 0.5) * 0.09, x = Math.cos(t) * a * r, y = Math.sin(t) * b * r; return [fx * of.size + x * Math.cos(turn) - y * Math.sin(turn), fy * of.size + x * Math.sin(turn) + y * Math.cos(turn)]; });
      _gdSlab(P, ring, of.deep * 0.8, 0.012, (rng() - 0.5) * 2 * of.askew, (rng() - 0.5) * 2 * of.askew, _gdRgb(of.tones[Math.floor(rng() * of.tones.length)]), 1, turn);
    }
  },
  // Crushed stone, heaped: small ones under, broken ones on top.
  gravel: (P, of, rng) => {
    const S = of.size, tones = of.tones.map(_gdRgb), side = Math.round(Math.sqrt(of.stones));
    P.grain = [0, 0, 3]; _gdFloor(P, 8, () => of.deep * 0.2, _gdRgb(of.base), () => 1);
    P.grain = [0, 0, 0.8];
    for (let i = 0; i < side * side; i++) { const [x, y] = _gdPlace(i, side, S, rng), [small, large] = of.radii || [0.0045, 0.014], r = small + (large - small) * Math.pow(rng(), 1.8); _gdStone(P, x, y, of.deep * (0.2 + rng() * 0.3), r, r * (0.4 + rng() * 0.6), 0.9, tones[Math.floor(rng() * tones.length)], 0.8 + rng() * 0.32, rng, 5 + i % 2); }
  },
  snow: (P, of, rng) => {
    const S = of.size, a = groundWave(21, 5), b = groundWave(22, 13), c = groundWave(23, 37), white = _gdRgb(of.base), brown = [_gdRgb('#6b5540'), _gdRgb('#8a7355')];
    const z = (u, v) => of.deep * (0.08 + 0.46 * a(u, v) + 0.24 * b(u, v) + 0.1 * c(u, v));
    P.grain = [0, 0, 6]; _gdFloor(P, 150, z, white, () => 1);
    for (let i = 0; i < of.clots; i++) { const x = rng() * S, y = rng() * S, r = 0.004 + 0.02 * Math.pow(rng(), 3); _gdLump(P, x, y, z(x / S, y / S) - r * 0.15, r, 0.55, white, 1, rng, 9); }
    P.grain = [0, 0, 0.5];                                      // a seed, a scale of bark, an end of a twig
    for (let i = 0; i < of.bits; i++) { const x = rng() * S, y = rng() * S; _gdStraw(P, x, y, z(x / S, y / S) + 0.002, rng() * 6.28, 0.003 + rng() * rng() * 0.02, 0.0005 + rng() * 0.0008, 0, (rng() - 0.5) * 0.5, brown[i % 2], 0.8 + rng() * 0.4); }
  },
  asphalt: (P, of, rng) => {
    const S = of.size, tones = of.tones.map(_gdRgb), a = groundWave(9, 40), side = Math.round(Math.sqrt(of.stones));
    P.grain = [0, 0, 1];
    _gdFloor(P, 120, (u, v) => 0.0014 * a(u, v), _gdRgb(of.base), () => 0.9);
    P.grain = [0, 0, 0.5];
    // The stones in it, worn level with the tar between them.
    for (let i = 0; i < side * side; i++) {
      const [x, y] = _gdPlace(i, side, S, rng), r = 0.0011 + 0.0042 * Math.pow(rng(), 2.4);
      _gdStone(P, x, y, 0, r, 0.0016 + rng() * 0.0016, 0.35, tones[Math.floor(rng() * tones.length)], 0.78 + rng() * 0.34, rng, 5 + (i % 3));
    }
  },
  concrete: (P, of, rng) => {
    const S = of.size, tones = of.tones.map(_gdRgb), a = groundWave(11, 30), b = groundWave(12, 90);
    P.grain = [0, 0, 1];
    _gdFloor(P, 150, (u, v) => 0.0009 * a(u, v) + 0.0007 * b(u, v), _gdRgb(of.base), () => 1);
    P.grain = [0, 0, 0.3];                                      // the sand worn bare, and pinholes
    for (let i = 0; i < of.stones; i++) { const x = rng() * S, y = rng() * S, r = 0.0006 + 0.0021 * Math.pow(rng(), 3); _gdLump(P, x, y, 0.0006, r, 0.35, tones[Math.floor(rng() * tones.length)], i % 9 ? 0.92 + rng() * 0.16 : 0.62, rng, 5); }
  },
};

// ── the photograph ──────────────────────────────────────────────────────────

// One stage and one program for the session: compiling it is most of a picture's time.
let _gdPhoto = null;                     // {stage, camera, mat}
function _gdCameras() { return _gdPhoto || (_gdPhoto = { stage: new THREE.Scene(), camera: new THREE.Camera(), mat: _gdPhotoMat() }); }
function _gdPhotoMat() {
  return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide,
    uniforms: { uSpan: { value: new THREE.Vector4() }, uDeep: { value: 1 }, uHeap: { value: new THREE.Vector4() } },
    vertexShader: `in vec3 aCol; in vec3 aGrain; uniform vec4 uSpan; uniform float uDeep; out vec3 vC, vN, vG; out float vZ;
void main() { vC = aCol; vN = normal; vG = aGrain; vZ = position.z / uDeep;
  gl_Position = vec4( ( position.xy - uSpan.xy ) / uSpan.zw * 2.0 - 1.0, 0.8 - 1.6 * clamp( vZ, -0.1, 1.1 ), 1.0 ); }`,
    fragmentShader: `in vec3 vC, vN, vG; in float vZ; uniform vec4 uHeap; layout(location = 0) out vec4 oC; layout(location = 1) out vec4 oF;
float h2( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
float n2( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f *= f * ( 3.0 - 2.0 * f );
  return mix( mix( h2( i ), h2( i + vec2( 1, 0 ) ), f.x ), mix( h2( i + vec2( 0, 1 ) ), h2( i + vec2( 1, 1 ) ), f.x ), f.y ); }
// Soil is crumbs and nothing else: balls of every size heaped on one another, each
// with its own shade. \`p\` is a place in the square, \`cells\` how many balls go across
// it, \`some\` the share of places with one; the same at both sides. Kept in \`top\`:
// which way the highest faces, and how high it is, in squares.
void heap( vec2 p, float cells, float some, inout vec4 top, inout float shade ) {
  vec2 q = p * cells, i = floor( q ), f = q - i;
  for ( int y = -1; y <= 1; y++ ) for ( int x = -1; x <= 1; x++ ) {
    vec2 g = vec2( float( x ), float( y ) ), c = mod( i + g, cells ) + cells * 0.37;
    if ( h2( c + 5.3 ) > some ) continue;
    vec2 o = g + vec2( h2( c + 0.17 ), h2( c + 7.31 ) ) - f; o *= 1.0 + 0.5 * ( n2( ( p + 3.0 ) * cells * 2.3 ) - 0.5 );
    float r = 0.42 + 0.46 * h2( c + 3.7 ), d = r * r - dot( o, o );
    if ( d <= 0.0 ) continue;
    float z = ( sqrt( d ) + ( h2( c + 9.1 ) - 0.75 ) * 0.7 ) / cells;
    if ( z > top.w ) { top = vec4( - o / r, sqrt( d ) / r, z ); shade = 0.8 + 0.4 * h2( c + 2.9 ); }
  }
}
void main() {
  if ( vG.z > 6.9 ) {
    // A fallen leaf: its midrib and side veins, blotched as it dries. What it is seen
    // by is laid over this (02k-litter.js); its own chance goes where the sky would.
    float across = abs( vG.y ), rib = 1.0 - smoothstep( 0.03, 0.1, across ), vein = 1.0 - smoothstep( 0.08, 0.2, abs( fract( ( vG.x - across * 0.32 ) * 7.0 ) - 0.5 ) * 2.0 * 0.5 );
    float dry = n2( vG.xy * vec2( 5.0, 2.6 ) + fract( vG.z ) * 91.0 );
    oC = vec4( clamp( vC * ( 0.8 + 0.3 * dry ) * ( 1.0 + 0.16 * rib + 0.07 * vein ) * ( 1.0 - 0.18 * smoothstep( 0.8, 1.0, across ) ), 0.0, 1.0 ), 1.0 );
    vec3 n = normalize( vN ); if ( n.z < 0.0 ) n = -n;
    oF = vec4( n.xy * 0.5 + 0.5, fract( vG.z ), clamp( vZ, 0.0, 1.0 ) );
    return;
  }
  if ( vG.z > 5.5 ) {
    // Snow: grains, all of one white; only which way they face differs.
    vec2 q = gl_FragCoord.xy;
    vec3 n = normalize( normalize( vN ) + vec3( n2( q * 0.85 ) - 0.5, n2( q.yx * 0.85 + 31.0 ) - 0.5, 0.0 ) * 0.42 + vec3( n2( q * 0.21 + 7.0 ) - 0.5, n2( q.yx * 0.21 + 3.0 ) - 0.5, 0.0 ) * 0.3 );
    oC = vec4( clamp( vC * ( 0.97 + 0.06 * n2( q * 0.8 ) ), 0.0, 1.0 ), 1.0 ); oF = vec4( n.xy * 0.5 + 0.5, 1.0, clamp( vZ + ( n2( q * 0.21 + 7.0 ) - 0.5 ) * 0.1, 0.0, 1.0 ) );
    return;
  }
  if ( vG.z > 4.5 ) {
    // Stone, blotched, pitted, a little uneven; concrete pavers less so. The place is in metres.
    vec2 p = vG.xy; float b = n2( p * 7.0 + 3.0 ) * 0.45 + n2( p * 29.0 ) * 0.33 + n2( p * 120.0 ) * 0.22, f = n2( gl_FragCoord.xy * 0.8 );
    vec3 n = normalize( normalize( vN ) + vec3( n2( p * 55.0 ) - 0.5, n2( p * 55.0 + 17.0 ) - 0.5, 0.0 ) * 0.34 + vec3( f - 0.5, n2( gl_FragCoord.yx * 0.8 + 9.0 ) - 0.5, 0.0 ) * 0.3 );
    oC = vec4( clamp( vC * ( 1.0 + ( vG.z > 4.8 ? 0.52 : 0.26 ) * ( b - 0.5 ) ) * ( 0.9 + 0.2 * f ), 0.0, 1.0 ), 1.0 ); oF = vec4( n.xy * 0.5 + 0.5, 1.0, clamp( vZ + ( b - 0.5 ) * 0.08, 0.0, 1.0 ) );
    return;
  }
  if ( vG.z > 3.5 ) {
    // A clod: a lump, and crumbs all over it.
    vec4 top = vec4( 0.0, 0.0, 1.0, -1.0 ); float shade = 0.8; heap( vG.xy, uHeap.x, 1.0, top, shade ); heap( vG.xy, uHeap.y, 0.35, top, shade );
    vec3 n = normalize( normalize( vN ) + top.xyz * vec3( 0.7, 0.7, 0.25 ) );
    oC = vec4( clamp( vC * shade * ( 0.86 + 0.28 * n2( gl_FragCoord.xy * 0.7 ) ), 0.0, 1.0 ), 1.0 ); oF = vec4( n.xy * 0.5 + 0.5, 1.0, clamp( vZ + max( top.w, 0.0 ) * uHeap.w * 0.5, 0.0, 1.0 ) );
    return;
  }
  if ( vG.z > 2.5 ) {
    vec4 top = vec4( 0.0, 0.0, 1.0, -1.0 ); float shade = 0.6; vec2 p = vG.xy;
    heap( p, uHeap.x, 1.0, top, shade ); heap( p, uHeap.y, 0.5, top, shade ); heap( p, uHeap.z, 0.2, top, shade );
    vec3 n = normalize( top.xyz + vec3( vN.xy, 0.0 ) + ( vec3( n2( gl_FragCoord.xy * 0.8 ), n2( gl_FragCoord.yx * 0.8 + 40.0 ), 0.5 ) - 0.5 ) * 0.5 );
    oC = vec4( clamp( vC * shade * ( 0.86 + 0.28 * n2( gl_FragCoord.xy * 0.7 ) ), 0.0, 1.0 ), 1.0 );
    oF = vec4( n.xy * 0.5 + 0.5, 1.0, clamp( vZ + max( top.w, 0.0 ) * uHeap.w, 0.0, 1.0 ) );
    return;
  }
  // Fibres along a chip where its grain says so; else a fine unevenness.
  float g = vG.z > 2.2 ? n2( vec2( vG.x * 3.0, vG.y * 340.0 ) ) * 0.55 + n2( vec2( vG.x * 1.3, vG.y * 90.0 ) ) * 0.45
    : vG.z > 1.5 ? n2( vec2( vG.x * 70.0, vG.y * 2100.0 ) ) * 0.6 + n2( vec2( vG.x * 240.0, vG.y * 420.0 ) ) * 0.4
    : n2( gl_FragCoord.xy * 0.9 ) * 0.6 + n2( gl_FragCoord.xy * 0.37 ) * 0.4;
  float a = vG.z > 1.5 ? 0.34 : 0.28 * vG.z;
  vec3 n = normalize( vN ); if ( n.z < 0.0 ) n = -n;
  oC = vec4( clamp( vC * ( 1.0 + a * ( g - 0.5 ) * 2.0 ), 0.0, 1.0 ), 1.0 );
  oF = vec4( n.xy * 0.5 + 0.5, 1.0, clamp( vZ, 0.0, 1.0 ) );
}` });
}

// `geo` seen from straight above: what lies in [x, y, wide, tall], W by H
// texels, as two arrays of bytes, colour and face. Null where the machine
// cannot. It leaves the renderer as it found it. `later`: a promise of the same,
// kept when the graphics card has drawn it; without, the page waits for the card.
function _gdPhotograph(geo, span, deep, W, H, heap, later) {
  if (typeof renderer === 'undefined' || !renderer) return null;
  const { stage, camera, mat } = _gdCameras(), rt = new THREE.WebGLRenderTarget(W, H, { samples: 4, depthBuffer: true, count: 2 });
  mat.uniforms.uSpan.value.set(...span); mat.uniforms.uDeep.value = deep;
  if (heap) mat.uniforms.uHeap.value.set(...heap, span[2] / deep);
  const mesh = new THREE.Mesh(geo, mat), keep = { target: renderer.getRenderTarget(), colour: renderer.getClearColor(new THREE.Color()), alpha: renderer.getClearAlpha(),
    auto: renderer.autoClear, shadows: renderer.shadowMap.autoUpdate };
  mesh.frustumCulled = false; stage.add(mesh);
  let map = null, face = null, come = null;
  try {
    renderer.shadowMap.autoUpdate = false; renderer.autoClear = false; renderer.setClearColor(0x000000, 0);
    renderer.setRenderTarget(rt); renderer.clear();
    renderer.render(stage, camera);
    map = new Uint8Array(W * H * 4); face = new Uint8Array(W * H * 4);
    if (later) {
      come = Promise.all([map, face].map((to, i) => renderer.readRenderTargetPixelsAsync(rt, 0, 0, W, H, to, undefined, i)));
      const gl = renderer.getContext(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null);      // or the next one to read a picture at once could not
    } else {
      renderer.readRenderTargetPixels(rt, 0, 0, W, H, map, undefined, 0);
      renderer.readRenderTargetPixels(rt, 0, 0, W, H, face, undefined, 1);
    }
  } catch (e) {
    map = null;
  } finally {
    renderer.setRenderTarget(keep.target); renderer.setClearColor(keep.colour, keep.alpha);
    renderer.autoClear = keep.auto; renderer.shadowMap.autoUpdate = keep.shadows;
    stage.remove(mesh); geo.dispose(); rt.dispose();
  }
  const got = () => (map && map.some((v) => v > 0) ? { map, face } : null);
  return later ? Promise.resolve(come).then(got) : got();
}

// A square's own patches would show across a yard as a grid, each a metre from
// the next. Taken out: every place is made as light as the whole, over a hand's breadth.
function _gdEven(map, W) {
  const N = 16, c = W / N, sum = new Float32Array(N * N * 3), all = [0, 0, 0];
  for (let y = 0, i = 0; y < W; y++) for (let x = 0; x < W; x++, i += 4) { const k = ((y / c | 0) * N + (x / c | 0)) * 3; sum[k] += map[i]; sum[k + 1] += map[i + 1]; sum[k + 2] += map[i + 2]; }
  for (let k = 0; k < sum.length; k++) { sum[k] /= c * c; all[k % 3] += sum[k] / (N * N); }
  const row = new Float32Array((N + 1) * 3);
  for (let y = 0, i = 0; y < W; y++) {
    const v = y / c - 0.5 + N, j = Math.floor(v), fv = v - j, r0 = j % N * N, r1 = (j + 1) % N * N;
    for (let q = 0; q <= N; q++) for (let k = 0; k < 3; k++) row[q * 3 + k] = all[k] / (sum[(r0 + (q + N - 1) % N) * 3 + k] * (1 - fv) + sum[(r1 + (q + N - 1) % N) * 3 + k] * fv);
    for (let x = 0; x < W; x++, i += 4) {
      const u = x / c + 0.5, q = (u | 0) * 3, fu = u - (u | 0);
      for (let k = 0; k < 3; k++) { const to = map[i + k] * (row[q + k] + ((q + 3 > N * 3 ? row[3 + k] : row[q + 3 + k]) - row[q + k]) * fu); map[i + k] = to > 255 ? 255 : to; }
    }
  }
}

// ── what the picture says about light ───────────────────────────────────────

// How much of the sky each place sees, into the face's blue: how high what
// stands round it stands, six ways out, at half the picture's fineness. Never
// none of it: what shuts the sky out is itself lit, and lights what is under it.
function groundOpenness(face, W, H, mm, wrap) {
  const w = W >> 1, h = H >> 1, R = 18, pw = w + 2 * R, high = new Float32Array(pw * (h + 2 * R)), open = new Float32Array(w * h), off = [], per = [];
  const side = (v, n) => (wrap ? (v + n) % n : v < 0 ? 0 : v >= n ? n - 1 : v);
  for (let y = -R; y < h + R; y++) for (let x = -R; x < w + R; x++) { const i = (side(y, h) * 2 * W + ((x + w) % w) * 2) * 4 + 3; high[(y + R) * pw + x + R] = (face[i] + face[i + 4] + face[i + W * 4] + face[i + W * 4 + 4]) / 1020; }
  for (let k = 0; k < 6; k++) for (const r of [2, 4, 9, R]) { const a = (k + 0.25) / 6 * Math.PI * 2; off.push(Math.round(Math.sin(a) * r) * pw + Math.round(Math.cos(a) * r)); per.push(mm / (r * 2)); }
  for (let y = 0, o = 0; y < h; y++) for (let x = 0, i = (y + R) * pw + R; x < w; x++, i++, o++) {
    const h0 = high[i]; let sum = 0;
    for (let k = 0; k < 24; k += 4) {
      const a = (high[i + off[k]] - h0) * per[k], b = (high[i + off[k + 1]] - h0) * per[k + 1], c = (high[i + off[k + 2]] - h0) * per[k + 2], d = (high[i + off[k + 3]] - h0) * per[k + 3];
      let t = a > b ? a : b; if (c > t) t = c; if (d > t) t = d;
      sum += t > 0 ? 1 / (1 + t * t) : 1;                       // the cosine squared of its horizon
    }
    open[o] = 80 + 175 * sum / 6;
  }
  for (let y = 0; y < H; y++) {
    const fy = Math.max(0, (y - 0.5) / 2), j = Math.min(h - 1, fy | 0), v = fy - j, a = j * w, b = Math.min(h - 1, j + 1) * w;
    for (let x = 0, o = y * W * 4 + 2; x < W; x++, o += 4) {
      const i = Math.max(0, (x - 1) >> 1), i1 = i + 1 < w ? i + 1 : i, u = x & 1 ? 0.25 : 0.75;
      face[o] = (open[a + i] * (1 - u) + open[a + i1] * u) * (1 - v) + (open[b + i] * (1 - u) + open[b + i1] * u) * v;
    }
  }
}

// What an eye too far off to see a blade sees of it: how much sun and how much
// sky reaches the places in sight, by how high the eye is (across, the sine of
// it) and how high the sun is (down). Followed on the picture itself, so a lawn
// is as bright from across the yard as it is at one's feet: looking along it
// one sees its lit tips, looking down on it the dark between them.
const GROUND_MEAN = 8;
function groundMeans(of, map, face, W) {
  const N = GROUND_MEAN, rng = mulberry32(31), out = new Uint8Array(N * N * 4), px = W / of.size, SAMPLES = 150, M = W - 1;
  const at = (x, y) => (((Math.round(y) % W) + W) % W * W + ((Math.round(x) % W) + W) % W) * 4;
  const luma = (i) => 0.21 * map[i] * map[i] + 0.72 * map[i + 1] * map[i + 1] + 0.07 * map[i + 2] * map[i + 2];
  // From (x, y) at height z along (dx, dy) texels while it falls or climbs by dz, until it meets something: where, or -1.
  const meet = (x, y, z, dx, dy, dz, steps) => {
    for (let k = 0; k < steps; k++) { x += dx; y += dy; z += dz; if (z >= 1) return -1; const i = at(x, y); if (face[i + 3] / 255 > z) return i; }
    return -1;
  };
  let all = 0; for (let k = 0; k < 600; k++) all += luma(at(rng() * M, rng() * M)); all /= 600;
  for (let v = 0; v < N; v++) {
    const sv = Math.max(0.06, v / (N - 1)), run = Math.sqrt(1 - sv * sv) / sv * of.deep * px, steps = Math.min(90, Math.max(6, Math.ceil(run / 3)));
    const seen = [];
    for (let k = 0; k < SAMPLES; k++) {
      const a = rng() * 6.283; let x = rng() * M, y = rng() * M;
      for (let k = 0; k < 4000 && map[at(x, y) + 3] < 250; k++) { x = rng() * M; y = rng() * M; }        // stones alone: only where there is one (and a picture may have none)
      const i = run < 0.5 ? at(x, y) : meet(x, y, 1, Math.cos(a) * run / steps, Math.sin(a) * run / steps, -0.999 / steps, steps);
      seen.push(i < 0 || map[i + 3] < 250 ? at(x, y) : i);
    }
    let sky = 0, bright = 0; for (const i of seen) { sky += face[i + 2] / 255; bright += luma(i); }
    for (let s = 0; s < N; s++) {
      const ss = Math.max(0.05, s / (N - 1)), c = Math.sqrt(1 - ss * ss), sr = c / ss * of.deep * px; let sum = 0;
      for (const i of seen) {
        const a = rng() * 6.283, lx = Math.cos(a), ly = Math.sin(a), z = face[i + 3] / 255, nx = face[i] / 127.5 - 1, ny = face[i + 1] / 127.5 - 1, nz = Math.sqrt(Math.max(0, 1 - nx * nx - ny * ny));
        const cos = (nx * lx + ny * ly) * c + nz * ss, lit = Math.max(0, cos) + (of.through || 0) * Math.max(0, -cos);
        if (lit <= 0) continue;
        const go = sr * (1 - z), n = Math.min(60, Math.max(3, Math.ceil(go / 3)));
        sum += lit * (meet((i / 4) % W, Math.floor(i / 4 / W), z + 0.03, lx * go / n, ly * go / n, (1 - z) / n, n) < 0 ? 1 : 0.5 * (of.through || 0));
      }
      const o = (s * N + v) * 4;
      out[o] = Math.min(255, 255 * sum / SAMPLES); out[o + 1] = 255 * sky / SAMPLES; out[o + 2] = Math.min(255, 127.5 * bright / SAMPLES / all); out[o + 3] = 255;
    }
  }
  return out;
}

// ── a square, ready to lay ──────────────────────────────────────────────────

function _gdTexture(data, w, h, colour, wrap, fine) {
  const t = new THREE.DataTexture(data, w, h, THREE.RGBAFormat);
  t.wrapS = wrap ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.wrapT = wrap === true ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  t.magFilter = THREE.LinearFilter; t.minFilter = wrap ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.generateMipmaps = !!wrap;
  if (colour) t.colorSpace = THREE.SRGBColorSpace;
  if (wrap && fine) t.anisotropy = Math.min(fine, renderer.capabilities.getMaxAnisotropy() || 1);
  t.needsUpdate = true;
  return t;
}

// A picture's colour, all of it.
function _gdTone(map) {
  const all = [0, 0, 0];
  for (let i = 0; i < map.length; i += 4) for (let k = 0; k < 3; k++) all[k] += map[i + k];
  return all.map((v) => v / (map.length / 4));
}

// A fringe is a cut-out: what is not blade is see-through, but for the dark the
// grass throws on what lies under its edge. `want`: the lawn's own colour (_gdTone).
function _gdCutOut(of, map, face, W, H, want) {
  const mean = [0, 0, 0]; let n = 0;
  for (let i = 0; i < map.length; i += 4) if (map[i + 3] > 250) { n++; for (let k = 0; k < 3; k++) mean[k] += map[i + k]; }
  // The same colour, seen from above, as the lawn it hangs from.
  for (let k = 0; k < 3; k++) mean[k] /= n || 1;
  for (let i = 0; i < map.length; i += 4) for (let k = 0; k < 3; k++) map[i + k] = Math.min(255, map[i + k] * want[k] / (mean[k] || 1));
  const wave = groundWave(83, 23), root = groundWave(84, 41);
  for (let y = 0, i = 0; y < H; y++) {
    const past = of.from + (y + 0.5) / H * of.tall, t = Math.min(1, Math.max(0, past / 0.07)), dark = past < -0.012 ? 0 : past < 0 ? 0.62 * (1 + past / 0.012) : 0.62 * (1 - t) * (1 - t);
    for (let x = 0; x < W; x++, i += 4) {
      // Thinning out into the lawn, so that side has no edge.
      const thin = Math.min(1, Math.max(0, (past - of.from) / 0.03 - 0.9 * root(x / W, y / H))), cut = past < 0 ? thin : 1;
      if (cut < 1) for (let k = 0; k < 4; k++) map[i + k] *= cut;
      const a = map[i + 3] / 255, s = dark * (0.7 + 0.6 * wave(x / W, 0.5)), all = a + (1 - a) * Math.min(1, s);
      for (let k = 0; k < 3; k++) map[i + k] = all > 0.004 ? (map[i + k] + 14 * (1 - a) * s) / all : want[k];       // the picture is colour times cover
      map[i + 3] = 255 * all;
      if (a < 0.02) { face[i] = face[i + 1] = 128; face[i + 2] = 255; }
    }
  }
}

// Stones or twigs alone, with nothing between them: their colour runs on where they
// end, or every edge would be drawn dark, and nothing lies flat, or as the picture
// shrinks every edge would lean to the same side, away from the sun or toward it.
function _gdAlone(map, face, chance) {
  const mean = [0, 0, 0]; let n = 0;
  for (let i = 0; i < map.length; i += 4) if (map[i + 3] > 250) { n++; for (let k = 0; k < 3; k++) mean[k] += map[i + k]; }
  for (let i = 0; i < map.length; i += 4) {
    const a = map[i + 3] / 255, some = a > 0.02;
    for (let k = 0; k < 3; k++) map[i + k] = some ? Math.min(255, map[i + k] / a) : mean[k] / (n || 1);
    for (let k = 0; k < (chance ? 3 : 2); k++) face[i + k] = some ? Math.min(255, face[i + k] / a) : 128;
  }
}

// The pieces of a square, as arrays: the same whatever the detail.
function groundBuilt(kind) {
  const of = GROUND_OF[kind], P = groundPen(of.size, 200000);
  GROUND_MAKE[of.make](P, of, mulberry32(481 + kind.length * 7));
  return P.arrays();
}
// Their picture from above, W by H, as _gdPhotograph gives it.
function groundPictured(kind, built, W, H, later) {
  const of = GROUND_OF[kind], geo = new THREE.BufferGeometry();
  for (const k of ['position', 'normal', 'aCol', 'aGrain']) geo.setAttribute(k, new THREE.BufferAttribute(built[k], 3));
  geo.setIndex(new THREE.BufferAttribute(built.index, 1));
  return _gdPhotograph(geo, [0, of.from || 0, of.size, of.tall || of.size], of.deep, W, H, of.heap, later);
}
// What the picture comes to: even, with how much sky each place sees, and what an
// eye far off sees of it. `map` and `face` are changed where they are. `want` for a fringe.
function groundRead(kind, map, face, W, H, want) {
  const of = GROUND_OF[kind], whole = !of.tpx;
  if (of.make === 'stepping' || of.alone || of.chance) _gdAlone(map, face, of.chance); else if (whole && of.make !== 'slabs' && !of.laid) _gdEven(map, W);
  if (!of.chance) groundOpenness(face, W, H, of.deep * W / of.size, whole);
  if (!whole) _gdCutOut(of, map, face, W, H, want);
  // Its colour as a whole, as light adds colours up.
  const mid = [0, 0, 0]; for (let i = 0; i < map.length; i += 28) for (let k = 0; k < 3; k++) mid[k] += Math.pow(map[i + k] / 255, 2.2);
  return { map, face, mid: mid.map((v) => v / (map.length / 28)), mean: whole && !of.chance ? groundMeans(of, map, face, W) : null };
}
function groundMade(kind, read, W, H) {
  const of = GROUND_OF[kind], wrap = of.tpx ? 'along' : true;
  return { of, size: of.size, deep: of.deep, mid: new THREE.Vector3(...read.mid), map: _gdTexture(read.map, W, H, true, wrap, 4), face: _gdTexture(read.face, W, H, false, wrap, 2),
           mean: read.mean ? _gdTexture(read.mean, GROUND_MEAN, GROUND_MEAN, false, false) : null };
}

// Half as fine at Balanced as at Lifelike: a quarter of the memory, and of the time.
const GROUND_SQUARES = {}, _GROUND_BUILT = new Map();       // (the second: pieces a thread worked out, until they are photographed)
function groundSize(kind) { const of = GROUND_OF[kind], fine = QUALITY > 1 ? 1 : 2; return { key: kind + '|' + fine, W: of.px / fine, H: (of.tpx || of.px) / fine }; }
let _gdStandIn = null;                                      // a picture of nothing, while a material is made for its program alone (28gb-aheadground.js)
function groundSquare(kind) {
  const of = GROUND_OF[kind];
  if (!of || !GROUND_MAKE[of.make]) return null;
  if (_gdStandIn) return { of, size: of.size, deep: of.deep, mid: new THREE.Vector3(), map: _gdStandIn, face: _gdStandIn, mean: _gdStandIn };
  const { key, W, H } = groundSize(kind);
  if (key in GROUND_SQUARES) return GROUND_SQUARES[key];
  const like = of.like && groundSquare(of.like); let made = null;
  if (!of.like || like) {
    const got = groundPictured(kind, _GROUND_BUILT.get(kind) || groundBuilt(kind), W, H);
    if (got) made = groundMade(kind, groundRead(kind, got.map, got.face, W, H, like && _gdTone(like.map.image.data)), W, H);
  }
  _GROUND_BUILT.delete(kind);
  return GROUND_SQUARES[key] = made;
}

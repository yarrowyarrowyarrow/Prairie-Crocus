// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html — it shares the global scope
// with its siblings (THREE and friends are globals set by the
// bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// How deep in a plant each place on it is (V4.84, F395). A plant made by hand
// (15j-byhand.js) was lit as if each of its leaves stood alone: the sun was kept
// off by what was in its way (the shadow map), and the sky by nothing, so the
// leaf at the foot of a thicket of stems had as much of it as the leaf on top.
// In 389 photographs of these plants the darkest tenth of what is green is less
// than half as bright as ours was, and that is where it was: the plant's inside.
//
// So a model's leaves and petals are counted, once, when it is built, into a
// coarse block of boxes over its own room, and each box looks for the sky thirteen
// ways: straight up, and round two rings. What stands in a way keeps off light
// by how much of it there is. Each vertex takes the answer at its own place. A
// leaf carries it in the brightness of its colour, which is where a leaf's shade
// is carried (01c-leaves.js), and everything else in `aDeep`, 0 for out in the
// open: a geometry that has none is lit as before. No triangle moves for it, and
// a plant's far picture is taken with it (15ia-handcards.js).

const HAND_DEPTH = {
  boxes: 9000,               // how many a plant's room is cut into, about
  stops: 0.55,               // of the light: what a layer of leaf over the whole of a box keeps off, its leaves lying every way
  own: 0.55,                 // how much of what is in a leaf's own box is between it and the sky
  least: 0.15,               // what no place is without: light comes through leaves, and off them
  // Where the sky is looked for: how far from straight up, how many ways round, how much of the whole.
  ways: [[0, 1, 0.15], [36, 6, 0.47], [66, 6, 0.38]],
};

// `parts`: [{pos, idx, k}], as a pen writes them (15j-byhand.js handPen), `k` how
// much of the light a square metre of it stops beside a leaf. Returns, for each,
// how deep each of its vertices is: 0 with the whole sky, 1 with none of it.
function handDepth(parts) {
  const C = HAND_DEPTH, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  const out = parts.map((p) => new Float32Array(p.pos.length / 3));
  for (const { pos } of parts) {
    for (let k = 0; k < 3; k++) {
      let a = lo[k], b = hi[k];
      for (let i = k, n = pos.length; i < n; i += 3) { const v = pos[i]; if (v < a) a = v; if (v > b) b = v; }
      lo[k] = a; hi[k] = b;
    }
  }
  const wide = [0, 1, 2].map((k) => Math.max(1e-5, hi[k] - lo[k]));
  if (!(hi[1] >= lo[1])) return out;
  const s = Math.max(Math.cbrt(wide[0] * wide[1] * wide[2] / C.boxes), Math.max(...wide) / 60);
  const [nx, ny, nz] = wide.map((v) => Math.max(1, Math.ceil(v / s))), row = nx, layer = nx * nz;
  const lost = new Float32Array(layer * ny), open = new Float32Array(layer * ny), [x0, y0, z0] = lo;
  for (const { pos, idx, k } of parts) {
    const f = k * C.stops / (2 * s * s);
    for (let i = 0, n = idx.length; i < n; i += 3) {
      const a = idx[i] * 3, b = idx[i + 1] * 3, c = idx[i + 2] * 3;
      const ax = pos[a], ay = pos[a + 1], az = pos[a + 2], bx = pos[b], by = pos[b + 1], bz = pos[b + 2], cx = pos[c], cy = pos[c + 1], cz = pos[c + 2];
      const ux = bx - ax, uy = by - ay, uz = bz - az, vx = cx - ax, vy = cy - ay, vz = cz - az;
      const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
      // Its box. (Its middle is inside the plant's own room, so a whole number of boxes from the first is what is left when the rest is dropped.)
      const j = ((ay + by + cy) / 3 - y0) / s | 0, l = ((az + bz + cz) / 3 - z0) / s | 0, o = ((ax + bx + cx) / 3 - x0) / s | 0;
      lost[(j < ny ? j : ny - 1) * layer + (l < nz ? l : nz - 1) * row + (o < nx ? o : nx - 1)] += f * Math.sqrt(x * x + y * y + z * z);
    }
  }
  // Each way in turn, a layer at a time from the top: what gets to a box is what got to the one above it that way, less what that one stopped.
  // (`past` has a rim of open sky as wide as the flattest way crosses in one layer, so that no box is asked whether it is there; and
  // what each box lets by, from its middle and from its far side, is worked out once for all the ways that are as steep. And light
  // that is down to nothing is none: numbers too small to write down in full take the machine many times as long to multiply.)
  const steep = Math.max(...C.ways.map(([deg]) => Math.tan(deg * Math.PI / 180))), rim = Math.floor(steep) + 2, wideRow = nx + 2 * rim;
  const here = new Float32Array(layer), past = new Float32Array(wideRow * (nz + 2 * rim)).fill(1), half = new Float64Array(layer * ny), through = new Float64Array(layer * ny);
  C.ways.forEach(([deg, many, share], r) => {
    const a = deg * Math.PI / 180, long = 1 / Math.cos(a), part = share / many, own = -C.own * long;
    for (let i = 0; i < lost.length; i++) { half[i] = lost[i] ? Math.exp(own * lost[i]) : 1; through[i] = lost[i] ? Math.exp(-long * lost[i]) : 1; }
    for (let d = 0; d < many; d++) {
      const az = 2 * Math.PI * (d + 0.5 * r) / many, dx = Math.tan(a) * Math.cos(az), dz = Math.tan(a) * Math.sin(az);
      const ix = Math.floor(dx), iz = Math.floor(dz), fx = dx - ix, fz = dz - iz;
      here.fill(1);
      for (let j = ny - 1; j >= 0; j--) {
        const base = j * layer;
        for (let z = 0, i = 0; z < nz; z++) {
          for (let x = 0, o = (z + rim) * wideRow + rim; x < nx; x++, i++, o++) {
            const lit = here[i], by = lit * through[base + i];
            open[base + i] += part * lit * half[base + i];
            past[o] = by > 1e-20 ? by : 0;
          }
        }
        if (!j) break;
        for (let z = 0, o = 0; z < nz; z++) {
          for (let x = 0, q = (z + iz + rim) * wideRow + ix + rim; x < nx; x++, o++, q++) {
            here[o] = (past[q] * (1 - fx) + past[q + 1] * fx) * (1 - fz) + (past[q + wideRow] * (1 - fx) + past[q + wideRow + 1] * fx) * fz;
          }
        }
      }
    }
  });
  // And each vertex between the boxes it is among.
  const mx = Math.max(0, nx - 2), my = Math.max(0, ny - 2), mz = Math.max(0, nz - 2), X = nx > 1 ? 1 : 0, Y = ny > 1 ? layer : 0, Z = nz > 1 ? row : 0;
  const most = 1 - C.least, ex = nx - 1, ey = ny - 1, ez = nz - 1;
  parts.forEach(({ pos }, q) => {
    const deep = out[q];
    for (let v = 0, i = 0, n = pos.length; i < n; v++, i += 3) {
      let gx = (pos[i] - x0) / s - 0.5, gy = (pos[i + 1] - y0) / s - 0.5, gz = (pos[i + 2] - z0) / s - 0.5;
      gx = gx > 0 ? (gx < ex ? gx : ex) : 0; gy = gy > 0 ? (gy < ey ? gy : ey) : 0; gz = gz > 0 ? (gz < ez ? gz : ez) : 0;
      let x = gx | 0, y = gy | 0, z = gz | 0;
      if (x > mx) x = mx;
      if (y > my) y = my;
      if (z > mz) z = mz;
      const fx = gx - x, fy = gy - y, fz = gz - z, ax = 1 - fx, az = 1 - fz, o = y * layer + z * row + x, p = o + Y;
      const low = (open[o] * ax + open[o + X] * fx) * az + (open[o + Z] * ax + open[o + X + Z] * fx) * fz;
      const top = (open[p] * ax + open[p + X] * fx) * az + (open[p + Z] * ax + open[p + X + Z] * fx) * fz;
      const sky = low * (1 - fy) + top * fy;
      deep[v] = most * (1 - (sky < 1 ? sky : 1));
    }
  });
  return out;
}

// ── and how hemmed in it is ─────────────────────────────────────────────────
//
// A plant in a planting stands among others, and it is they that make a bed
// dark at its foot. What each neighbour keeps off is how much of the way round
// it takes up, and how far up from the level it stands over the place that is
// looking: so a neighbour as tall takes from a plant's foot and nothing from its
// top, and one that stands over it takes from all of it. A tree's crown begins
// above the ground, and light comes in under it.
const HAND_CROWD = {
  herb: 0.21,                // of the light that meets a herb, what stays in it: from the side ten made plants cover 9 to
                             // 35 hundredths of the box they stand in, on the mean 21 (V4.84's plan)
  thick: 0.75,               // and that meets a shrub or a tree in full leaf
  bare: 0.35,                // and that much of that where its leaves are down
  bole: 0.3,                 // where the crown of what is over 2.5 m begins, as a share of its height
  over: 0.55,                // what a crown keeps off is this much of what a neighbour in the bed would: light comes in
                             // under it, and off the ground the sun is on beside it
  most: 0.7,                 // never more than this: light comes off everything
  reach: 4,                  // how many times its own height away a plant still counts
};
// For the plants of a scene: a function that says of one of them, standing at
// `x`, `y` and `h` metres tall, how much of the sky the others keep off it:
// [at its foot, at its top]. `thick` (15ie-patch.js patchThick) says how much more there is
// of one that stands as a patch: so much denser it is to its neighbours, and its own shoots
// stand in one another's shade at the foot. They are all about as tall, and so not at the top.
function handCrowds(all, month, thick) {
  // Each is found from the square it stands in: 2 m of them for what reaches no further, and for the rest one sheet
  // of squares for each power of two. (Two squares far apart may go by one number: whoever is too far is left out.)
  const C = HAND_CROWD, step = 2, boxes = new Map(), large = new Map(), down = seasonLeavesDown(month), square = (a, b) => a * 4096 + b;
  let nth = 0;
  for (const q of all || []) {
    const h = typeof bodyHeightOf === 'function' ? bodyHeightOf(q) : q.height_m || 0.3, woody = /tree|shrub/.test(q.plant_type || '');
    const many = thick && !woody ? thick(q) : null, herb = (n) => 1 - (1 - C.herb) ** n;
    const o = { q: q, x: q.x, y: q.y, h: h, r: Math.max(0.05, (q.canopy_m || 0.3) / 2), low: woody && h > 2.5 ? C.bole * h : 0, self: many ? herb(many.within) : 0,
                k: (woody ? C.thick : many && many.beside > 1 ? herb(many.beside) : C.herb) * (woody && h > 2.5 ? C.over : 1) * (woody && down && !/evergreen/.test(q.foliage_type || '') ? C.bare : 1) };
    const reach = o.r + C.reach * h, far = reach > step, wide = far ? 2 ** Math.ceil(Math.log2(reach * 1.001)) : step;
    if (far && !large.has(wide)) large.set(wide, new Map());
    const sheet = far ? large.get(wide) : boxes, at = square(Math.floor(q.x / wide), Math.floor(q.y / wide));
    o.nth = nth++;
    if (sheet.has(at)) sheet.get(at).push(o); else sheet.set(at, [o]);
  }
  const keeps = (o, d, z) => {               // what `o` keeps off a place `z` up, `d` from its middle
    const rise = o.h - z, foot = Math.max(0, o.low - z);
    if (rise <= 0) return 0;
    if (d < o.r) return o.k * (1 - 0.5 * d / o.r) * Math.min(1, rise / (0.25 * o.h)) * o.r * o.r / (o.r * o.r + foot * foot);
    const near = d - o.r + 0.3 * o.r, up = (v) => v * v / (v * v + near * near);
    return o.k * Math.asin(o.r / d) / Math.PI * (up(rise) - up(foot));
  };
  // Who can reach a square of 2 m, in the order they are asked: the far-reaching as they come in the scene (a
  // product's last figure is the order's), then the rest. The larger squares hold the smaller whole, so it is one
  // list for every plant that stands in one, and a park's herbs stand many to a square.
  const about = new Map(), long = typeof _lbLen2 === 'function' ? _lbLen2 : Math.hypot;       // (03c-leafy.js: the same number, sooner)
  const near = (x, y) => {
    const a = Math.floor(x / step), b = Math.floor(y / step), at = a * 67108864 + b;       // (each its own number)
    if (about.has(at)) return about.get(at);
    const over = [], some = [], round = (sheet, wide, to) => {
      const c = Math.floor(x / wide), d = Math.floor(y / wide);
      for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const o of sheet.get(square(c + i, d + j)) || []) {
        // (Out of the reach of all of the square: so no plant in it asks.)
        const dx = Math.max(a * step - o.x, o.x - (a + 1) * step, 0), dy = Math.max(b * step - o.y, o.y - (b + 1) * step, 0), far = o.r + C.reach * o.h;
        if (dx * dx + dy * dy <= far * far * 1.0001) to.push(o);
      }
    };
    large.forEach((sheet, wide) => round(sheet, wide, over));
    over.sort((a, b) => a.nth - b.nth);
    round(boxes, step, some);
    const all = over.concat(some);
    about.set(at, all);
    return all;
  };
  return (p, x, y, h) => {
    let foot = 1, top = 1;
    for (const o of near(x, y)) {
      const dx = o.x - x, dy = o.y - y, far = o.r + C.reach * o.h;
      if (o.q === p) { if (o.self) foot *= 1 - o.self * (1 - 0.5 * Math.min(1, long(dx, dy) / o.r)); continue; }
      if (dx * dx + dy * dy > far * far * 1.0001) continue;
      const d = long(dx, dy);
      if (d > far) continue;
      foot *= 1 - keeps(o, d, 0); top *= 1 - keeps(o, d, h);
    }
    return [Math.min(C.most, 1 - foot), Math.min(C.most, 1 - top)];
  };
}
// What gets to a petal `d` deep, for a shader. A leaf takes most of the light that meets it; a petal passes most of it
// on, off its face and through it (`through`), so a flower is nearly as light inside its head as out of it and only
// stronger in colour, which is how the inside of a yellow daisy looks. (Shaded as leaves are, a planned bed's flowers
// were a quarter duller than their photographs, and they are what it is looked at for.) A stem is dark, and is shaded.
const HAND_PASS = `
vec3 hdPass( vec3 c, float through, float d ) { return vec3( 1.0 - d ) / ( 1.0 - 0.97 * min( c * ( 1.0 + through ), 1.0 ) * d ); }
`;
// The same in a shader, before a place's height is turned into the world's: `up`, 0 a plant's foot and 1 its top.
const HAND_CROWD_SKY = (up) => `( 1.0 - mix( aCrowd.x, aCrowd.y, pow( clamp( ${up}, 0.0, 1.0 ), 2.0 ) ) )`;
// A plant's own material (15j-byhand.js handMaterial): a leaf's light by `vLeafAO`, everything else's by `vHandDeep`.
function handCrowdLit(shader, leaf) {
  shader.vertexShader = 'attribute vec2 aCrowd;\n' + shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n'
    + (leaf ? 'vLeafAO *= ' + HAND_CROWD_SKY('position.y') + ';' : 'vHandDeep = 1.0 - ( 1.0 - vHandDeep ) * ' + HAND_CROWD_SKY('position.y') + ';'));
}
if (typeof module !== 'undefined') module.exports = { handDepth, HAND_DEPTH, handCrowds, HAND_CROWD, HAND_PASS };

// html/scene3d/02s-loose.js — what lies loose on the ground (V5.12, F431).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// The ground is a photograph of what it is made of (02g-ground.js), and two people
// who were shown it said the same of leaves and mulch: "a flat print, with a
// hard edge". What says otherwise in a yard is the piece on top of the others, which
// stands up from them and has a shaded side, and the ones that have strayed: a leaf
// a step out on the lawn, chips over the edge of a bed, a pebble. So some of
// them lie here as themselves, curled leaves, splinters, stones, over the picture of
// the rest, thick on it and thinning past its rim.
//
// Not crumbs of soil: from the street, toward the sun, each showed its shaded side and a bed
// was peppered with black, and from a step away they were balls on soil that looked
// better without them. A bed is heaped (02n-lie.js), which is what it lacked.
//
//   buildLoose(group, sc)   all of a yard's, one mesh to a shape
//   stepLoose()             of those, the ones that show from where the eye is
//
// They are of what is under them and say nothing it does not: how many there are is an
// estimate, nothing counts them, and none lies where something else does. Snow covers
// them. Stylised has none.

// `all`: how many there may be in a yard, `most`: and how many are drawn; `dot`: from how many of the picture's dots on a piece shows.
// `per`: how many lie on a square metre of it; `rim`: how many to a metre of its edge, and `out` how far past it they
// stray; `long`: their length (m); `wide`: their width beside it; `lie`: how steeply they can lean; `up`: how much of it
// shows; `tones`: whose colours (the ground's own maker's), lit as what stands clear of the rest is.
const LOOSE = {
  all: 24000, most: [0, 4000, 10000], dot: 1.2,
  of: {
    leaves: [{ as: 'leaf', per: 120, rim: 46, out: 0.75, long: [0.045, 0.098], wide: [0.5, 0.85], lie: 0.55, up: 0.012, tones: 'drift', light: 1.02 }],
    mulch: [{ as: 'chip', per: 34, rim: 30, out: 0.16, long: [0.018, 0.066], wide: [0.16, 0.34], lie: 0.4, up: 0.006, tones: 'mulch', light: 0.92 }],
    wood_chips: [{ as: 'chip', per: 34, rim: 34, out: 0.18, long: [0.018, 0.066], wide: [0.16, 0.34], lie: 0.4, up: 0.006, tones: 'mulch', light: 1.5 }],
    rain_garden: [{ as: 'chip', per: 26, rim: 26, out: 0.14, long: [0.03, 0.1], wide: [0.07, 0.16], lie: 0.35, up: 0.005, tones: 'shreds', light: 0.95 }],
    bare: [{ as: 'lump', per: 7, rim: 4, out: 0.09, long: [0.008, 0.034], wide: [0.66, 0.95], lie: 0.4, up: 0.1, tones: 'pebbles', light: 0.86 }],
    gravel: [{ as: 'lump', per: 10, rim: 64, out: 0.13, long: [0.009, 0.027], wide: [0.55, 0.95], lie: 0.9, up: 0.12, tones: 'gravel', light: 0.86 }],
  },
};
const _LS = { geo: {}, mat: {} };

// ── the pieces, a unit long along x ─────────────────────────────────────────

// A leaf: folded a little along its middle, curled up at its sides or its ends as it dried, no two edges alike. `own`
// which: long, round, lobed, cut deep, and one torn half away (V5.12: all of one oval, they were cut out with a punch).
const _LS_LEAVES = [['oval', 0.35, 0.55, 0.25, 0.95], ['round', -0.12, 1.25, -0.35, 1.25], ['lobed', 0.7, 0.3, 0.5, 0.78], ['cut', 0.5, 0.9, -0.2, 1.3], ['round', 0.9, 0.7, 0.6, 1.15]];
function _lsLeaf(own) {
  const [form, ends, sides, twist, fat] = _LS_LEAVES[own], w = _UP_FORM[form], n = Math.max(7, w.length), m = 5, rng = mulberry32(0x51ea + own * 977), pos = [], col = [], ix = [];
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1), k = t * (w.length - 1), a = Math.min(w.length - 2, Math.floor(k)), half = 0.5 * fat * (w[a] + (w[a + 1] - w[a]) * (k - a)), u = t - 0.5, sway = 0.05 * Math.sin(t * 5 + own);
    for (let j = 0; j < m; j++) {
      const v = j / 2 - 1, e = Math.abs(v), torn = own === 4 && v > 0 && t > 0.3 ? 0.18 + 0.5 * rng() * (1 - t) : 1, rag = (e === 1 ? 1 - 0.13 * rng() : 1) * torn, y = sides * 0.32 * half * e * e + ends * 1.1 * u * u * (0.5 + 0.5 * e) + twist * u * v * half + 0.03 * half * (1 - e) + 0.02 * (rng() - 0.5) * e;
      pos.push(u, y, v * half * rag * (1 - 0.18 * sides * e) + sway);
      const l = (j === 2 ? 0.8 : e === 1 ? 0.88 : 1.04) * (0.94 + 0.12 * rng()); col.push(l, l * (e === 1 ? 0.93 : 1), l * (e === 1 ? 0.84 : 1));
    }
  }
  for (let i = 0; i + 1 < n; i++) for (let j = 0; j + 1 < m; j++) { const a = i * m + j; ix.push(a, a + 1, a + m, a + 1, a + m + 1, a + m); }
  const s = pos.length / 3, q = [pos[6], pos[7], pos[8]]; pos.push(q[0], q[1], q[2] - 0.012, q[0], q[1], q[2] + 0.012, q[0] - 0.34, q[1] + 0.1, q[2] + 0.05); for (let k = 0; k < 9; k++) col.push(0.7);
  ix.push(s, s + 1, s + 2);
  return _lsGeo(pos, col, ix);
}
// A splinter: thicker at one end, broken across at both.
function _lsChip() {
  const rng = mulberry32(0xc41), pos = [], col = [], ix = [], ends = [[-0.5, 0.36, 0.05], [-0.18, 0.5, 0.075], [0.2, 0.44, 0.07], [0.5, 0.2, 0.03]];
  for (const [x, w, h] of ends) for (const [z, y, l] of [[-w, 0, 0.62], [-w * 0.82, h, 1.02], [w * 0.8, h * 1.15, 1.08], [w, 0, 0.66]]) { pos.push(x + (rng() - 0.5) * 0.12, y, z); col.push(l, l, l); }
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { const a = i * 4 + j; ix.push(a, a + 1, a + 4, a + 1, a + 5, a + 4); }
  ix.push(0, 2, 1, 0, 3, 2, 12, 13, 14, 12, 14, 15);
  const g = _lsGeo(pos, col, ix).toNonIndexed(); g.computeVertexNormals(); return g;
}
// A pebble.
function _lsLump() {
  const g = new THREE.IcosahedronGeometry(0.5, 0), p = g.attributes.position, at = new Map(), rng = mulberry32(0x10f), pos = [], col = [], ix = [];
  for (let i = 0; i < p.count; i++) {
    const q = [p.getX(i), p.getY(i), p.getZ(i)], k = q.map((v) => Math.round(v * 500)).join(); let v = at.get(k);
    if (v === undefined) {
      const r = 0.8 + 0.3 * rng(), l = 0.66 + 0.44 * Math.min(1, Math.max(0, q[1] / 0.4 + 0.55)); at.set(k, v = pos.length / 3);
      pos.push(q[0] * r, q[1] * r * 0.78, q[2] * r); col.push(l, l, l);
    }
    ix.push(v);
  }
  g.dispose(); return _lsGeo(pos, col, ix);
}
function _lsGeo(pos, col, ix) {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(ix); g.computeVertexNormals(); return g;
}
const _LS_MAKE = { ...Object.fromEntries(_LS_LEAVES.map((_, i) => ['leaf' + i, () => _lsLeaf(i)])), chip: _lsChip, lump: _lsLump };
const _lsShape = (name) => _LS.geo[name] || (_LS.geo[name] = _LS_MAKE[name]());
// A pebble is lit half as the ground it lies on: from the street, toward the sun, only its shaded side is seen, and what
// the lit ground round it throws back at that is not worked out here. Without it a gravel path was peppered with black.
function _lsMat(as) {
  const of = as === 'lump' ? 'lump' : 'flat'; let mat = _LS.mat[of];
  if (!mat) {
    mat = _LS.mat[of] = Object.assign(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, side: THREE.DoubleSide }), { name: 'loose' });
    if (of === 'lump') {
      mat.onBeforeCompile = (shader) => { shader.fragmentShader = shader.fragmentShader.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize( normal + 1.1 * ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz );'); };
      mat.customProgramCacheKey = () => 'loose|lump';
    }
  }
  return mat;
}
function looseShared() { return { geos: Object.values(_LS.geo), mats: Object.values(_LS.mat) }; }          // (what a rebuild must not free: 05-flowers.js)

// ── where they lie ──────────────────────────────────────────────────────────

const _lsTones = (of) => (of === 'pebbles' ? GROUND_OF.crust.pebbles : GROUND_OF[of].tones).map((c) => new THREE.Color(c));

// Every piece of `s` of one sort: [x, y, how long, how wide beside it, which way, how it leans, its share of the way out].
function _lsLaid(sc, s, row, share, rng) {
  const ring = s.ring, taken = _tuftTaken(sc, s), box = _tuftBox(ring, 0), out = [], cell = Math.sqrt(1 / (row.per * share)), size = () => row.long[0] + (row.long[1] - row.long[0]) * Math.pow(rng(), row.as === 'leaf' ? 0.9 : 2.2);
  const put = (x, y, off) => { if (!taken(x, y)) out.push([x, y, size() * (1 - (row.as === 'lump' ? 0.65 : 0.35) * off), row.wide[0] + (row.wide[1] - row.wide[0]) * rng(), rng() * 6.283, off]); };
  for (let y = box[1]; y < box[3]; y += cell) for (let x = box[0]; x < box[2]; x += cell) { const a = x + rng() * cell, b = y + rng() * cell; if (_inRing(a, b, ring)) put(a, b, 0); }
  // Past its edge, in drifts: many here, hardly any there.
  let run = rng() * 9; const step = 1 / (row.rim * share);
  for (let i = 0; i < ring.length; i++) {
    const [ax, ay] = ring[i], [bx, by] = ring[(i + 1) % ring.length], l = Math.hypot(bx - ax, by - ay); if (l < 1e-6) continue;
    let nx = (by - ay) / l, ny = -(bx - ax) / l; if (_inRing((ax + bx) / 2 + nx * 0.02, (ay + by) / 2 + ny * 0.02, ring)) { nx = -nx; ny = -ny; }
    for (let t = step * rng(); t < l; t += step * (0.4 + 1.2 * rng())) {
      if (rng() > 0.55 + 0.45 * Math.sin((run + t) * 2.3 + 1.4 * Math.sin((run + t) * 0.8))) continue;
      const off = Math.pow(rng(), 1.9), d = row.out * off * 1.25 - 0.03; put(ax + (bx - ax) * t / l + nx * d, ay + (by - ay) * t / l + ny * d, Math.max(0.02, off));
    }
    run += l;
  }
  return out;
}

// All of a yard's, as numbers: {shape: {count, at: a matrix each, col: a colour, long: its length, squared}}.
function _lsAll(sc) {
  const all = []; let want = 0;
  for (const s of sc.surfaces || []) for (const row of LOOSE.of[s.kind] || []) if (s.ring && s.ring.length > 2) { all.push([s, row]); want += _tuftArea(s.ring) * row.per + row.rim * s.ring.reduce((l, p, i) => l + Math.hypot(p[0] - s.ring[(i + 1) % s.ring.length][0], p[1] - s.ring[(i + 1) % s.ring.length][1]), 0); }
  const share = Math.min(1, LOOSE.all / Math.max(1, want)), by = {}, out = {}, t = sc.terrain || null, m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ'), at = new THREE.Vector3(), big = new THREE.Vector3(), c = new THREE.Color();
  for (const [s, row] of all) {
    const rng = mulberry32((Math.round(s.ring[0][0] * 100) * 7919) ^ Math.round(s.ring[0][1] * 100) ^ (row.as.length * 131 + row.per)), tones = _lsTones(row.tones), lift = s.lift_m || 0, on = typeof liesOn === 'function' ? liesOn(s) : groundHeightAt;
    for (const p of _lsLaid(sc, s, row, share, rng)) { const as = row.as === 'leaf' ? 'leaf' + Math.floor(rng() * _LS_LEAVES.length) : row.as; (by[as] = by[as] || []).push([p, row, tones[Math.floor(rng() * tones.length)], row.light * (0.8 + 0.4 * rng()), rng(), rng(), lift, on]); }
  }
  for (const as in by) {
    const list = by[as], lump = as === 'lump', flat = /^leaf/.test(as), of = out[as] = { count: list.length, at: new Float32Array(list.length * 16), col: new Float32Array(list.length * 3), long: new Float32Array(list.length) };
    list.forEach(([[x, y, long, wide, turn, off], row, tone, light, r1, r2, lift, on], i) => {
      const over = lump && row.lie > 1 ? 6.283 : row.lie;
      e.set((r1 - 0.5) * over, turn, (r2 - 0.5) * over); q.setFromEuler(e);
      at.set(x, on(x, y, t) + lift + (lump ? row.up * long : row.up * (0.4 + 0.9 * r1)) + (off > 0 && !lump ? 0.008 : 0) + 0.004, -y);
      big.set(long, long * (flat ? 0.7 + 0.6 * r2 : lump ? 0.62 + 0.4 * r2 : 0.8), long * wide);
      m.compose(at, q, big).toArray(of.at, i * 16); c.copy(tone).multiplyScalar(light).toArray(of.col, i * 3); of.long[i] = long * long;
    });
  }
  return out;
}
let _loose = null;                       // the month's that stands: {all: [{mesh, of: its numbers}], last: where the eye was}
function buildLoose(group, sc) {
  _loose = null;
  if (typeof QUALITY === 'undefined' || QUALITY === 0 || seasonSnow(sc.month || 6)) return 0;
  const laid = lieKept('loose', () => _lsAll(sc)), most = LOOSE.most[QUALITY], all = []; let n = 0;
  for (const as in laid) {
    const of = laid[as], mesh = new THREE.InstancedMesh(_lsShape(as), _lsMat(as), Math.min(of.count, most));
    mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(3 * Math.min(of.count, most)), 3);
    mesh.name = 'loose:' + as; mesh.receiveShadow = true; mesh.userData.count = of.count; mesh.frustumCulled = false; mesh.count = 0;
    group.add(mesh); all.push({ mesh, of }); n += of.count;
  }
  if (n) _loose = { all, last: null };
  return n;
}
// A pebble is less than a dot of the picture from ten metres off, and a park's paths have tens of thousands of them.
// So each is drawn out to where it still shows, and where that is more than there may be, those that look longest. It
// is worked out again when the eye has gone a step (02r-blades.js asks, in every frame).
function stepLoose(still) {
  const L = _loose; if (!L) return;
  const e = camera.position, high = Math.min(1100, renderer.getDrawingBufferSize(_LS.size || (_LS.size = new THREE.Vector2())).y || 700), k = high / (2 * Math.tan(camera.fov * Math.PI / 360) * LOOSE.dot), was = L.last;
  if (was && was[3] === k && Math.hypot(was[0] - e.x, was[1] - e.y, was[2] - e.z) < (still ? 1e-6 : 0.25)) return;
  const most = LOOSE.most[QUALITY], shows = (of, i, far) => { const x = of.at[i * 16 + 12] - e.x, y = of.at[i * 16 + 13] - e.y, z = of.at[i * 16 + 14] - e.z; return x * x + y * y + z * z < of.long[i] * far; };
  let far = k * k;
  for (let turn = 0; turn < 12; turn++) { let n = 0; for (const { of } of L.all) for (let i = 0; i < of.count; i++) if (shows(of, i, far)) n++; if (n <= most) break; far *= Math.max(0.2, Math.min(0.92, most / n)); }
  for (const { mesh, of } of L.all) {
    const at = mesh.instanceMatrix, col = mesh.instanceColor, room = at.count; let n = 0;
    for (let i = 0; i < of.count && n < room; i++) if (shows(of, i, far)) { for (let c = 0; c < 16; c++) at.array[n * 16 + c] = of.at[i * 16 + c]; for (let c = 0; c < 3; c++) col.array[n * 3 + c] = of.col[i * 3 + c]; n++; }
    mesh.count = n; mesh.visible = n > 0;
    for (const [a, size] of [[at, 16], [col, 3]]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * size); a.needsUpdate = true; }
  }
  L.last = [e.x, e.y, e.z, k];
}

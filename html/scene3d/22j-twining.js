// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P10 and P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── A twining vine at life size (V4.69, F369) ───────────────────────────────
//
// The owner, of the Twining Honeysuckle: *"This whole plant but especially the
// flowers need work."* 22-vines.js says where a vine's stems run: up the
// shrub or the tree beside it, on the crown that is on screen, or over the
// ground where there is nothing to climb. What was laid along them was a
// painted shoot of nine leaves, the same for every species of one leaf shape,
// and a stem was a wire of one thickness.
//
// A woody vine now carries what a shrub's crown has carried since V4.64
// (22d-woodysprays.js): **branch ends of its own**, built leaf by leaf from its
// row in 22c-leafrows.js, at life size, photographed for the month and lit leaf
// by leaf. And it says where each of its shoots ends (`sites`), so that its
// flowers and its fruit are parts made by hand like a shrub's
// (22k-woodyparts.js; the two species' are 22w-climbers.js).
//
// Two rules of its own:
//
//   * **It is built in the frame of what it climbs.** The leaves, the stems and
//     the shoots' ends are written in the host's own units and placed by the
//     host's own matrix, so the wind moves a vine and its host as one thing.
//     Built in the yard's metres, a vine up a three-metre dogwood swung by a
//     third of what the dogwood did, and its flowers by a third amount again.
//   * **How many shoots it has follows from the ground it covers**: the side of
//     the host it is on, or its own spread on the ground, `cover` times over in
//     leaves as they are seen. A vine lets its host show through it.
//
// Estimates, stated (P9): every number here. How closely a vine clothes what it
// climbs was read off photographs (417626925, a clematis over a young spruce;
// 419191264 and 181601975, the honeysuckle over a bank and as a thicket).

const TWINE = {
  cover: [0.6, 0.85],                // how many times over its leaves are to cover the side it is on, and its patch of ground (SPRIG.cover is a crown's)
  most: 1200,                        // shoots one vine may have
  end: 0.28,                         // how long one shoot is (metres), to the nearest length SPRIG.step gives
  stem: [0.0028, 0.0013],            // the radius of a stem at its root and at its end
  shoot: [0.0011, 0.0007],           // and of its side shoots
  // How its stems lie on the host (22-vines.js _climbPaths): out from the surface
  // by a share of the radius and by metres, which is in among its outermost leaves;
  // rising `foot` metres apart; winding `wind` metres to each side as they climb,
  // once every `pitch`; a side shoot every so many steps, so long.
  lay: { proud: 0, out: -0.02, foot: 0.07, wind: 0.02, pitch: 0.42, every: 4, long: [0.18, 0.3] },
  run: 0.35,                         // of the shoots a length of stem has, the share it has where it runs along the ground
  bare: 0.12,                        // of the climb from its root, the share that carries none
};
// What differs from species to species.
const TWINERS = {
  'lonicera dioica': { cover: [0.62, 0.65], end: 0.28 },
  'clematis occidentalis': { cover: [0.46, 0.85], end: 0.3, stem: [0.0024, 0.0012] },
  'clematis ligusticifolia': { cover: [0.6, 0.85], end: 0.3, stem: [0.0045, 0.0016] },      // (over a saskatoon, 106791759; a finger thick at its root)
};

// What a vine is drawn by here, or null: one whose leaves nobody has read, one
// that dies to the ground in winter (a peavine, a vetch: 22b-vineleaves.js), a
// probe's and a picture tool's `by_rule`, or graphics that cannot take the
// pictures. Those keep their painted shoots.
function twinerFor(p) {
  if (!p || p.by_rule || !vineReadFor(p) || (p.foliage_type || '') === 'herbaceous') return null;
  if (window.woodySpraysCan && !woodySpraysCan()) return null;
  const L = Math.max(0.01, (p.leaf_size_cm || 6) / 100), q = Object.create(p);
  q.drawn = Object.assign({}, p.drawn, { leaf_m: L, leaf_shape: p.leaf_shape, arrangement: p.leaf_arrangement });
  const row = sprigRowFor(q);                                      // 22c-leafrows.js
  if (!row || row.needled) return null;
  return Object.assign({}, TWINE, TWINERS[(p.species || '').toLowerCase()], { row: row, L: L, drawn: q.drawn });
}

// Its branch end (22d-woodysprays.js). (28gc-aheadwoody.js asks too, for a vine that is not built yet.)
function twinerEnd(own) { return _spAt(own.row.key, own.row, own.L, Math.max(0, Math.round(Math.log(own.end / 0.1) / Math.log(SPRIG.step)))); }

// The frame a vine is built in: its host's as it was drawn (22-vines.js), or its own root.
function twineFrame(p, H, gy) {
  return H || { x: p.x, z: -p.y, gy: gy, sxz: 1, sy: 1, rotY: 0 };
}

// A vine's leaves and stems along `paths`, in the frame `W`, as geometry: pure,
// so a test can build one under Node. `land(x, z)`: how high the ground is
// there. Null where it would have no shoot at all.
function twineGeo(own, paths, W, rng, land) {
  const F = Object.assign(_lbNew(), { uv: [], along: [], side: [] }), S = Object.assign(_lbNew(), { wd: [] });
  const cs = Math.cos(W.rotY), sn = Math.sin(W.rotY);
  // Into the host's own axes, in metres from its foot.
  const way = (v) => [v.x * cs - v.z * sn, v.y, v.x * sn + v.z * cs];
  const into = (v) => { const q = way({ x: v.x - W.x, y: v.y - W.gy, z: v.z - W.z }); return q; };
  const sp = twinerEnd(own);
  const G = { F: F, tips: [], feet: [] }, up = [], all = [];
  // Every stem's length, by where shoots may stand on it.
  let total = 0;
  for (const pa of paths) {
    let run = 0;
    const at = [0];
    for (let j = 1; j < pa.pts.length; j++) {
      const w = pa.gnd && pa.gnd[j] ? own.run : pa.low && pa.low[j] ? 0 : 1;
      run += w * pa.pts[j - 1].distanceTo(pa.pts[j]);
      at.push(run);
    }
    all.push(at); total += run;
  }
  const n = Math.min(own.most, Math.max(4, Math.round(own.cover[paths.climbing ? 0 : 1] * paths.area / (sp.leaf * SPRIG.seen))));
  let owed = 0;
  paths.forEach((pa, i) => {
    const at = all[i], long = at[at.length - 1], main = !pa.side;
    // Its wood: thinner to its end, a strip that faces the eye (02f-bark.js).
    const [r0, r1] = main ? own.stem : own.shoot, last = pa.pts.length - 1;
    for (let j = 1; j <= last; j++) {
      const a = into(pa.pts[j - 1]), b = into(pa.pts[j]), r = (k) => r0 + (r1 - r0) * Math.pow(k / last, 0.7);
      woodStrip(S, a, b, r(j - 1), r(j), 0.72 + 0.2 * j / last);
    }
    owed += total > 0 ? n * long / total : 0;
    const many = Math.floor(owed);
    owed -= many;
    for (let k = 0; k < many; k++) {
      // Its last shoot carries the stem on; the others stand off it, to one side and the other.
      const end = k === many - 1, want = long * (end ? 1 : (k + 0.25 + 0.5 * rng()) / many);
      let j = 1;
      while (j < last && at[j] < want) j++;
      const A = pa.pts[j - 1], C = pa.pts[j], N = pa.nrm[j], f = Math.min(1, Math.max(0, (want - at[j - 1]) / Math.max(1e-6, at[j] - at[j - 1])));
      const w = { x: A.x + (C.x - A.x) * f, y: A.y + (C.y - A.y) * f, z: A.z + (C.z - A.z) * f };
      const ground = land ? land(w.x, w.z) - W.gy : 0, from = into(w), on = _lbUnit(way({ x: C.x - A.x, y: C.y - A.y, z: C.z - A.z })), out = _lbUnit(way(N));
      const flat = !paths.climbing || (pa.gnd && pa.gnd[j]), side = (k % 2 ? 1 : -1) * (0.7 + 0.3 * rng());
      let across = _lbCross(on, out);
      across = _lbLen(across[0], across[1], across[2]) < 1e-4 ? [1, 0, 0] : _lbUnit(across);
      // The side its leaves turn to the light: out from the host and up; up, on the ground.
      // Each a little its own way, along the host and round it, never by the frame's own axes: a vine is one vine
      // whichever way its host was turned.
      const lift = flat ? 1.6 : 0.25 + 0.75 * rng(), much = flat ? 0.45 : 0.5, a = 1 + 1.6 * much * (rng() - 0.5), b = 1.6 * much * (rng() - 0.5);
      const face = _lbUnit([out[0] * a + across[0] * b, out[1] * a + across[1] * b + lift + much * (rng() - 0.5), out[2] * a + across[2] * b]);
      // The way it runs: on along its stem, out from the host, and to its own side of the stem.
      const go = end ? [1, 0.3, 0] : flat ? [0.45 + 0.3 * rng(), 0.1, side] : [0.2 + 0.4 * rng(), 0.4 + 0.7 * rng(), 0.8 * side];
      let T = [0, 1, 2].map((c) => on[c] * go[0] + out[c] * go[1] + across[c] * go[2]), Nn = face;
      if (flat) T = _lbAdd(T, Nn, -(T[0] * Nn[0] + T[1] * Nn[1] + T[2] * Nn[2]));      // on the ground it lies along it
      T = _lbUnit(T);
      Nn = _lbUnit(_lbAdd(Nn, T, -(T[0] * Nn[0] + T[1] * Nn[1] + T[2] * Nn[2])));
      const base = F.pos.length / 3, shade = (0.8 + 0.2 * rng()) * (flat ? 0.95 : 0.78 + 0.22 * Math.min(1, from[1] / Math.max(0.3, own.top || 1)));
      from[1] -= ground;
      woodySprigCard(G, sp, from, T, Nn, 0.88 + 0.24 * rng(), shade, rng);              // 22d-woodysprays.js
      for (let v = base; v < F.pos.length / 3; v++) F.pos[3 * v + 1] += ground;
      const m = G.tips.length - 1;
      G.tips[m][1] += ground; G.feet[m][1] += ground; G.feet[m].root[1] += ground;
      // What flowers is what stands out to the light: not the runner at its foot, nor low on the climb.
      up.push(!(pa.gnd && pa.gnd[j]) && w.y >= own.floor && (flat || T[0] * out[0] + T[1] * out[1] + T[2] * out[2] > 0.35));
    }
  });
  if (!F.idx.length) return null;
  const sy = 1 / W.sy, sxz = 1 / W.sxz;
  const leaves = _wdGeometry(F, sy, sxz), stems = _wdGeometry(S, sy, sxz);              // 03d-woody.js
  leaves.setAttribute('uv', new THREE.Float32BufferAttribute(F.uv, 2));
  woodyWears(leaves, { sprig: sp }, F, sy, sxz);
  const some = (q) => q.filter((_, i) => up[i]);
  leaves.userData.sites = stems.userData.sites = woodySites({ R: 1, H: 1 }, some(G.tips), some(G.feet), sxz, sy, 0);
  leaves.userData.gain = stems.userData.gain = 1;
  leaves.userData.woody = { triangles: (F.idx.length + S.idx.length) / 3, stemTriangles: S.idx.length / 3, shoots: G.tips.length, end: sp.h, asked: n };
  return { leaves: leaves, stems: stems };
}

// Draw the vine `p` along `paths`, on the host drawn in the frame `H` (null:
// on the ground), and note where it stands as every tree and shrub is noted,
// for its flowers and its fruit. False where its picture could not be taken.
function buildTwiner(p, own, paths, H, gy, rng, month, terrain) {
  const d = p.drawn || {}, W = twineFrame(p, H, gy);
  own.floor = paths.climbing ? gy + 0.3 * (d.height_m || 1) : -Infinity;
  own.top = d.height_m || 1;
  if (paths.climbing) {
    // The foot of each stem has shed its leaves.
    for (const pa of paths) pa.low = pa.pts.map((q) => q.y < gy + own.bare * (d.height_m || 1));
  }
  const geo = twineGeo(own, paths, W, rng, paths.climbing ? null : (x, z) => terrainHeightAt(x, -z, terrain));
  if (!geo) return false;
  const cut = crownLook(geo.leaves, p, month);                                          // 22f-spraylook.js
  if (!cut) { geo.leaves.dispose(); geo.stems.dispose(); return false; }
  const wears = { items: [p], leaves: 'shrubLeaf', surf: leafSurfaceFor(p) }, leaves = instancedMesh(geo.leaves, 1, crownMaterial(wears, cut));
  wearCut(leaves, cut, wears, month);
  const bark = barkClassFor(p), stems = instancedMesh(geo.stems, 1, woodMaterial(p, bark, geo.stems, true));
  stems.renderOrder = WOOD_ORDER;
  const place = (mesh, col) => setInst2(mesh, 0, W.x, W.gy, W.z, W.sxz, W.sy, W.sxz, W.rotY, col);
  place(leaves, bodyColor(p, month));
  place(stems, fadeToward(woodColour(p, geo.stems, p.bark_color || '#8a7458'), p.opacity));
  for (const [mesh, part] of [[stems, 'vine_stem'], [leaves, 'vine']]) {
    mesh.userData.pick = [p.common_name || '']; mesh.userData.pickId = [p.plant_id];
    mesh.userData.part = part;
    plantsGroup.add(mesh);
  }
  leaves.userData.vineCards = geo.leaves.userData.woody.shoots;
  noteVineHost(p, [geo.leaves, geo.stems], W.x, W.gy, W.z, W.sxz, W.sy, W.rotY);         // 22-vines.js
  return true;
}

window.twinerFor = twinerFor;
window.buildTwiner = buildTwiner;
if (typeof module !== 'undefined') module.exports = { TWINE: TWINE, TWINERS: TWINERS, twineGeo: twineGeo };

// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html — it shares the global scope
// with its siblings (THREE and friends are globals set by the
// bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P5 — see docs/DESIGN_PHILOSOPHY.md
//
// Where a flower or a fruit sits on the plant it belongs to (V3.48).
//
// Until V3.48 a bloom was put at a random spot in a disc over the plant, at a
// random height near its top, and a fruit likewise. Nothing tied either to the
// stems and leaves that were drawn. Read against photographs of the region's
// 250 natives, 83 plants had flowers hanging in the air: heads hovering above
// bare stalk tips, a shrub's flowers in a flat cap over it, berries beside the
// bush. The body is already drawn when the flowers are, so they are put on it:
//
// * a herb's flowers go on its stem tips, the highest points of its drawn body,
//   one inflorescence to a tip, the tallest tips first;
// * a shrub's or a tree's go on the outside of its crown, all the way round and
//   from a quarter of its height up, which is where a saskatoon carries them;
// * fruit goes where the flowers were.
//
// Vines and succulents keep their own anchors (22-vines.js, 24-succulents.js).
// An anchor is {x, y, z, nx, nz, top}: a point in the scene, the way out from
// the plant there, and `top` when the bloom's top is to be at the point (a
// stem's tip) and not its middle (a twig in a crown). `twig` says the point is
// the very end of a twig that is drawn, so what grows there starts at it (V4.64).

let _BLOOM_BODY = new Map();         // plant -> where its body was drawn
const _TIP_CACHE = new Map();        // geometry uuid -> stem tips, unit frame
const _CROWN_CACHE = new Map();      // geometry uuid -> crown points, unit frame

function bloomBodiesReset() { _BLOOM_BODY.clear(); }

// A herb's body, noted by 04-quality.js buildHerbLayer as it places it. `k`: how far
// it gives to the wind (its material's `sway`). A grass or a mat notes no `geo`: its
// flowers stand where the flower layers put them, and go as it goes (V5.44).
function noteBloomBody(p, geo, x, gy, z, sxz, sy, rotY, k) {
  if (!_BLOOM_BODY.has(p)) _BLOOM_BODY.set(p, { geo, x, gy, z, sxz, sy, rotY, k });
}

// The highest point of the body in each cell of a grid laid over it: its stem
// tips, tallest first. Points in the lower three quarters are leaves, not tips.
function _stemTips(geo) {
  // A body built from the plant's own numbers says where its stems end (03c-leafy.js).
  if (geo.userData && geo.userData.tips) return geo.userData.tips;
  let tips = _TIP_CACHE.get(geo.uuid);
  if (tips) return tips;
  const pos = geo.attributes.position, G = 9, cells = new Map();
  let top = 0;
  for (let i = 0; i < pos.count; i++) top = Math.max(top, pos.getY(i));
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    if (y < top * 0.75) continue;
    const key = Math.floor((x + 0.5) * G) * 64 + Math.floor((z + 0.5) * G);
    const c = cells.get(key);
    if (!c || y > c.y) cells.set(key, { x, y, z });
  }
  tips = Array.from(cells.values()).sort((a, b) => b.y - a.y);
  _TIP_CACHE.set(geo.uuid, tips);
  return tips;
}

// The outermost point of a crown in each bearing and height band, from a
// quarter of the way up. Ordered so that any few of them are spread round it.
function _crownPoints(geos) {
  // A shrub built from its own numbers says where its shoots end (03d-woody.js).
  if (geos[0].userData && geos[0].userData.crown) return geos[0].userData.crown;
  const key = geos.map(g => g.uuid).join('|');
  let pts = _CROWN_CACHE.get(key);
  if (pts) return pts;
  const AZ = 16, BANDS = 6, cells = new Map();
  let top = 0;
  for (const geo of geos) {
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) top = Math.max(top, pos.getY(i));
  }
  for (const geo of geos) {
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const t = y / (top || 1);
      if (t < 0.25) continue;
      const r = Math.hypot(x, z);
      const k = Math.floor((Math.atan2(z, x) + Math.PI) / (2 * Math.PI) * AZ) % AZ
        + AZ * Math.min(BANDS - 1, Math.floor((t - 0.25) / 0.75 * BANDS));
      const c = cells.get(k);
      if (!c || r > c.r) cells.set(k, { x, y, z, r });
    }
  }
  const all = Array.from(cells.values());
  pts = [];
  for (let i = 0, j = 0; i < all.length; i++, j = (j + 5) % all.length) {
    while (all[j] === null) j = (j + 1) % all.length;
    pts.push(all[j]); all[j] = null;
  }
  _CROWN_CACHE.set(key, pts);
  return pts;
}

const _bm = new THREE.Matrix4(), _bq = new THREE.Quaternion();
const _bv = new THREE.Vector3(), _bs = new THREE.Vector3(), _bp = new THREE.Vector3();
const _bUp = new THREE.Vector3(0, 1, 0);

function _toScene(points, b, top) {
  _bq.setFromAxisAngle(_bUp, b.rotY);
  _bm.compose(_bv.set(b.x, b.gy, b.z), _bq, _bs.set(b.sxz, b.sy, b.sxz));
  return points.map((u) => {
    _bp.set(u.x, u.y, u.z).applyMatrix4(_bm);
    const dx = _bp.x - b.x, dz = _bp.z - b.z, d = Math.hypot(dx, dz) || 1;
    const a = { x: _bp.x, y: _bp.y, z: _bp.z, nx: top ? 0 : dx / d, nz: top ? 0 : dz / d, top };
    // The points the stem was drawn through below its tip, where the body
    // noted them (V4.41, F363): a flower's stalk leaves the stem on them
    // (15i-backs.js stalkFrom).
    if (u.down) {
      a.down = u.down.map((q) => {
        _bp.set(q[0], q[1], q[2]).applyMatrix4(_bm);
        return { x: _bp.x, y: _bp.y, z: _bp.z };
      });
    }
    return a;
  });
}

// The anchors for `count` blooms or fruit on plant `p`, or null when the plant's
// body is not one this chunk knows (the caller then places them as it did).
function bloomAnchors(p, count, month) {
  const own = (window.vineAnchorsFor && vineAnchorsFor(p))             // V2.89
    || (window.succulentAnchorsFor && succulentAnchorsFor(p))         // V2.93
    || (window.pondAnchorsFor && pondAnchorsFor(p));                  // V3.67b
  if (own) return own;
  const herb = _BLOOM_BODY.get(p);
  if (herb && herb.geo) {
    const tips = _stemTips(herb.geo);
    return tips.length ? _toScene(tips.slice(0, Math.max(1, count)), herb, true) : null;
  }
  const woody = window.vineHostOf && vineHostOf(p);
  if (!woody || !woody.geos.length) return null;
  // A shrub notes its leaves first and its stems second; out of leaf, a flower
  // is on the twigs. A crown whose branch ends are built leaf by leaf
  // (22d-woodysprays.js) has the same twigs in every month.
  const twigs = !!(woody.geos[0].userData && woody.geos[0].userData.sprig);
  const bare = !twigs && typeof leafless === 'function' && leafless(p, month);
  const geos = bare && p.plant_type === 'shrub' && woody.geos.length > 1
    ? [woody.geos[1]] : woody.geos;
  const pts = _crownPoints(geos);
  if (!pts.length) return null;
  const out = _toScene(pts, woody, false);
  if (twigs) for (const a of out) a.twig = true;
  return out;
}

// How many inflorescences a shrub or tree carries: by the size of its crown,
// and never fewer than its recorded count. It was nine for every shrub, and the
// recorded counts are a forb's (14 for a saskatoon): a 4 m saskatoon in flower
// is white all over, and fourteen racemes on it are fourteen specks. A
// knee-high rose still holds about a dozen.
const WOODY_BLOOMS_MAX = 90;
function woodyBloomCount(p) {
  const c = Math.max(0.3, p.canopy_m || 1), h = Math.max(0.3, p.height_m || 1);
  return Math.max(8, p.flowering_stems || 0,
                  Math.min(WOODY_BLOOMS_MAX, Math.round(8 * c * h)));
}

// How much larger than life a shrub's or tree's flower is drawn. A big shrub
// carries thousands of flowers and ninety clusters are drawn, so each drawn one
// stands for many, the trade V2.88 made inside a cluster: at life size a 4 m
// saskatoon's flowers were single pixels and the shrub never read as in flower.
// 1 up to 1.5 m, rising to 2.5 at 6 m and over. An estimate: nothing records
// how much of a crown its flowers cover. A crown whose leaves are their own
// size (22d-woodysprays.js) carries flowers and fruit of theirs: a dogwood's
// berries were as large as grapes beside them (V4.64).
function woodyBloomGain(p) {
  const host = window.vineHostOf && p.plant_type !== 'vine' && vineHostOf(p);
  if (host && host.geos.length && host.geos[0].userData.sprig) return 1;
  // A vine is seen on its host from the host's distance (V3.67b): at life size
  // a vetch's racemes and a honeysuckle's clusters were specks on a shrub, and
  // at 1.4 a peavine's still were among the leaves it lies over. 1.8, an
  // estimate like the rest, whatever the climb.
  if (p.plant_type === 'vine') return 1.8;
  if (p.plant_type !== 'tree' && p.plant_type !== 'shrub') return 1;
  return Math.max(1, Math.min(2.5, 1 + ((p.height_m || 1) - 1.5) / 3));
}

// How many clusters a shrub in full flower carries this year: by the surface
// of its crown, and never fewer than were recorded (moved from 15c-woodybloom.js,
// at its ceiling, in V3.67b).
function woodyBloomCards(p) {
  // A wildflower's clusters are the ones counted on it (15e-heads.js, V3.64).
  if (p.plant_type !== 'tree' && p.plant_type !== 'shrub' && p.plant_type !== 'vine') return Math.max(1, p.flowering_stems || 6);
  const r = Math.max(0.15, (p.canopy_m || 1) / 2), h = Math.max(0.2, bodyHeightOf(p));
  const byCrown = Math.round(Math.PI * r * (r + 2 * h) * 0.7 * WOODY_BLOOM_PER_M2);
  return Math.min(WOODY_BLOOM_MAX, Math.max(8, p.flowering_stems || 0, byCrown));
}

// A tree, a shrub or a vine: a plant whose flowers are carried on cards.
const woodyKind = (p) => p.plant_type === 'tree' || p.plant_type === 'shrub' || p.plant_type === 'vine';

// ── a flower goes where its plant goes (V5.44, F367) ────────────────────────
//
// The flowers of a plant that was not made by hand, their backs and stalks and its
// fruit are shapes beside its body, each with a row of numbers of its own. No wind
// moved those until V5.44: the leaves went to and fro under flowers that stood. Now
// each corner of one goes as its plant does at that height (01b-surface.js
// applyWindShader, 'bends'), so a stalk stays on its stem and a flower on its stalk.

// Where `p` has its foot, how wide and how tall it is drawn, how it is turned and how
// far it gives. null: nothing of it moves (a cactus, what floats, a vine's own leaves).
function swayFrame(p) {
  const own = _BLOOM_BODY.get(p), wood = !own && window.vineHostOf && vineHostOf(p);
  return own || (wood ? { x: wood.x, gy: wood.gy, z: wood.z, sxz: wood.sxz, sy: wood.sy, rotY: wood.rotY, k: SWAY } : null);      // (all wood gives alike)
}

// The numbers of `master`, and room for rows of its own beside them.
function geoOwn(master) {
  const g = new THREE.BufferGeometry();
  g.index = master.index;
  for (const name in master.attributes) g.setAttribute(name, master.attributes[name]);
  if (!master.boundingSphere) master.computeBoundingSphere();   // (three.js would read every vertex again for each mesh)
  g.boundingSphere = master.boundingSphere.clone();
  g.userData.of = master.userData.of || master.uuid;            // (the shape it is: 21g-seats.js)
  return g;
}

// Each row of `geo` is of the plant `who` has there. `points`: its rows are its points.
function ridesOn(geo, who, points) {
  const n = who.length, host = new Float32Array(4 * n), at = new Float32Array(4 * n), frames = new Map();
  for (let i = 0, o = 0; i < n; i++, o += 4) {
    const p = who[i];
    let f = frames.get(p);
    if (f === undefined) frames.set(p, f = swayFrame(p));
    host[o + 3] = 1;
    if (!f) continue;
    host[o] = f.x; host[o + 1] = f.z; host[o + 2] = f.rotY; host[o + 3] = f.sxz;
    at[o] = f.gy; at[o + 1] = 1 / f.sy; at[o + 3] = f.k;
  }
  for (const [name, rows] of [['aHost', host], ['aAt', at]]) geo.setAttribute(name, points ? new THREE.BufferAttribute(rows, 4) : new THREE.InstancedBufferAttribute(rows, 4));
  return geo;
}

// Into the picture with a mesh of flowers, backs, stalks or fruit: `who` has the plant
// of each, for the name under the pointer and for the wind.
function flowersStand(mesh, who, part) {
  mesh.geometry = ridesOn(geoOwn(mesh.geometry), who);
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.userData.pick = who.map((p) => p.common_name || '');
  mesh.userData.pickId = who.map((p) => p.plant_id);
  if (part) mesh.userData.part = part;
  plantsGroup.add(mesh);
  return mesh;
}

window.woodyBloomCards = woodyBloomCards;
window.noteBloomBody = noteBloomBody;
window.bloomBodiesReset = bloomBodiesReset;
window.bloomAnchors = bloomAnchors;
window.woodyBloomCount = woodyBloomCount;

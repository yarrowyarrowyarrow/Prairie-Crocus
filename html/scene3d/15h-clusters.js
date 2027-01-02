// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive) and P5
// — see docs/DESIGN_PHILOSOPHY.md
//
// ── A cluster of flowers, near the eye, is flowers (V4.35, F360) ────────────
//
// V4.34 photographed the plants from an insect's distance and ranked what was
// left: first, *"a cluster is still a flat card"*. A fireweed's spike, a
// goldenrod's plume, a yarrow's flat top and every flower cluster on every
// shrub is one picture of its flowers on a card, or two crossed
// (15c-woodybloom.js, V3.49). From across the yard that is right, and it is
// why a saskatoon can be white all over in May: a cluster is two triangles,
// so a shrub carries five hundred. From thirty centimetres, which is where
// the fly view puts the eye, it is a 128-pixel picture on a sheet of paper.
// The owner, 19 December 2026: *"Do flower clusters."*
//
// So a cluster is two things, and the eye's distance says which:
//
//   * **far, the card**, as it was, and nothing about it changes;
//   * **near, the flowers**: the cluster built in three dimensions from the
//     same characters the card was painted from (its architecture, how many
//     flowers it holds, one flower's share of its width, the petal count)
//     and two the card never used (the petal's shape, and whether the flower
//     is radial or bilateral, so a milk-vetch's are pea flowers). Flowers
//     stand round an axis on a spike, on stalks down a raceme, in a cone on a
//     panicle, in a flat-topped dome on a corymb, in tiers on a whorl, over a
//     ball on a cyme; the top of a spike or a raceme is still in bud, because
//     they open from the foot; an axis and stalks hold them.
//
// The swap costs a bounded amount whatever the garden holds: only the
// NEAR_BLOOMS.most clusters nearest the eye, within NEAR_BLOOMS.reach, are
// flowers at any moment (stepNearBlooms, from the loop). A cluster's geometry
// is built in THE CARD'S OWN FRAME (a unit wide, a unit tall, standing on the
// origin), so it takes the card's instance matrix as it is: the same place,
// size and lean, and whatever moves a card (the walker's brush, the year
// slider's growth) moves its flowers, copied each frame. The card is not
// moved to hide it, for the same reason: it is collapsed in its own shader
// (`aGone`), and stays where every other chunk expects it, pickable.
//
// What nothing records, and is a stated estimate here, the same for every
// species (P9): how the flowers are spaced, how far each stands off its axis
// and nods, how much of a spike is in bud (BUD_SHARE), the green of a stalk
// (STALK_GREEN). What a cluster IS comes from the plant's own record.

const NEAR_BLOOMS = {
  reach: [0, 2.6, 4.2],     // metres from the eye, by Detail (none at Stylised)
  most: [0, 44, 110],       // clusters drawn as flowers at once
  florets: [0, 30, 48],     // flowers to a cluster, at most
  keep: 1.15,               // one already shown stays to this share of the reach
  every: 160,               // ms between choosing again
  cone: 0.33,               // cos² of the half-angle that counts as in front (55 degrees)
  beside: 6,                // what is outside it counts as this many times as far, squared
};
// The share of a spike or raceme, from its tip down, that is still in bud.
const BUD_SHARE = 0.16;
const STALK_GREEN = '#6f8a4c';
// How much larger than its share a flower may be drawn to fill a cluster of
// more flowers than the Detail draws.
const FLORET_GAIN_MAX = 2.2;

// ── where the flowers of a cluster stand ────────────────────────────────────
//
// In the card's frame: x and z from −0.5 to 0.5 about the axis, y from 0 (the
// shoot's end) to 1. Each layout follows the picture 15c-woodybloom.js paints
// for the same architecture (_wbMask), turned about the axis, so a cluster is
// the same size and shape either side of the swap. Returns
// [{x, y, z, ax, ay, az, size, bud}]: where, which way it faces, its width in
// card widths, and whether it is a bud. `sh` is one flower's share of the
// card's width; `n` how many to draw. Pure: the test runs it under Node.
function clusterPlan(arch, n, sh, rnd) {
  const out = [];
  const put = (x, y, z, ax, ay, az, size, bud) => {
    const k = Math.hypot(ax, ay, az) || 1;
    out.push({ x, y, z, ax: ax / k, ay: ay / k, az: az / k, size, bud: !!bud });
  };
  const GOLD = 2.39996;
  n = Math.max(1, Math.round(n));
  switch (arch) {
    case 'solitary': case 'head':
      // One flower, facing out of the card as it was painted.
      put(0, 0.5, 0, 0, 0, 1, 0.94, false);
      break;
    case 'raceme': case 'spike': {
      // Up the axis, each a little off it and facing out, smaller and closer
      // toward the tip, the last of them buds.
      const off = Math.min(0.2, sh * 0.55) * (arch === 'raceme' ? 1.15 : 0.85);
      for (let i = 0; i < n; i++) {
        const y = 0.08 + 0.84 * (i + 0.5) / n, t = 1 - 0.55 * Math.pow(y, 1.5);
        const a = i * GOLD, r = off * (0.6 + 0.4 * rnd()) * t;
        const bud = y > 1 - 0.08 - BUD_SHARE * 0.84;
        put(Math.cos(a) * r, y, Math.sin(a) * r, Math.cos(a), arch === 'raceme' ? 0.35 : 0.55,
            Math.sin(a), sh * t * (0.85 + 0.3 * rnd()) * (bud ? 0.55 : 1), bud);
      }
      break;
    }
    case 'panicle':
      // A cone, widest low down: the goldenrod's plume.
      for (let i = 0; i < n; i++) {
        const y = 0.05 + 0.9 * Math.pow((i + 0.5) / n, 1.4);
        const a = i * GOLD, r = 0.4 * Math.pow(1 - y, 0.7) * Math.sqrt(0.25 + 0.75 * rnd());
        put(Math.cos(a) * r, y, Math.sin(a) * r, Math.cos(a), 0.9, Math.sin(a),
            sh * (0.85 + 0.3 * rnd()), false);
      }
      break;
    case 'whorl': {
      // Rings round the stem: the mints.
      const per = Math.max(3, Math.round(n / 3));
      for (const y of [0.2, 0.5, 0.8]) {
        for (let i = 0; i < per; i++) {
          const a = (i / per) * Math.PI * 2 + y * 3;
          put(Math.cos(a) * 0.3, y + (rnd() - 0.5) * 0.06, Math.sin(a) * 0.3,
              Math.cos(a), 0.3, Math.sin(a), sh * (0.85 + 0.3 * rnd()), false);
        }
      }
      break;
    }
    case 'corymb': case 'umbel':
      // Flat-topped: flowers from different heights reaching one low dome.
      for (let i = 0; i < n; i++) {
        const q = Math.sqrt((i + 0.5) / n), a = i * GOLD;
        put(Math.cos(a) * q * 0.44, 0.64 + 0.2 * (1 - q * q), Math.sin(a) * q * 0.44,
            Math.cos(a) * q * 0.5, 1, Math.sin(a) * q * 0.5, sh * (0.85 + 0.3 * rnd()), false);
      }
      break;
    default:
      // A cyme, and a globe: flowers over a ball, facing out.
      for (let i = 0; i < n; i++) {
        const v = 1 - 1.7 * (i + 0.5) / n;                  // from the top to below the middle
        const r = Math.sqrt(Math.max(0, 1 - v * v)), a = i * GOLD;
        put(Math.cos(a) * r * 0.4, 0.52 + v * 0.38, Math.sin(a) * r * 0.4,
            Math.cos(a) * r, v + 0.25, Math.sin(a) * r, sh * (0.85 + 0.3 * rnd()), false);
      }
  }
  return out;
}

// How many flowers a cluster is drawn with: as many as cover it about once at
// one flower's width (a card paints as many as fill its outline), never more
// than the plant's own count, nor than the Detail allows.
function clusterFlorets(arch, sh, has, most) {
  if (arch === 'solitary' || arch === 'head') return 1;
  const long = arch === 'raceme' || arch === 'spike' || arch === 'panicle' || arch === 'whorl';
  const want = (long ? 0.42 : 0.5) / (sh * sh);
  return Math.max(3, Math.min(most, Math.max(1, Math.round(has || most)), Math.round(want)));
}

// Which clusters are flowers now. `d2`: each cluster's squared distance from
// the eye; `shown`: a Set of those drawn as flowers already. One within
// `reach` comes in; one already in stays to `reach * keep`, so a cluster at
// the edge does not flicker as the eye drifts; the nearest `most` win.
// Returns their indices, nearest first. Pure: the test runs it under Node.
function nearChoice(d2, shown, reach, keep, most) {
  const r2 = reach * reach, k2 = r2 * keep * keep, pick = [];
  for (let i = 0; i < d2.length; i++) {
    if (d2[i] <= r2 || (d2[i] <= k2 && shown.has(i))) pick.push(i);
  }
  pick.sort((a, b) => d2[a] - d2[b]);
  return pick.length > most ? pick.slice(0, most) : pick;
}

// ── a cluster's geometry ────────────────────────────────────────────────────

// One open flower in 15-florets.js's frame (1.0 across, facing +y), small:
// the mid petal of 15g-petals.js, at most six of them (a cluster's flowers
// are seen a centimetre across), or its tube; a pea's or a mint's as it is.
function _clusterFloret(spec) {
  const sym = spec.sym === 'bilateral' ? 'bilateral' : 'radial';
  const shape = spec.shape || 'oval';
  // A cluster of a few large flowers (an evening primrose's) gets the fine
  // petal and up to twelve of them; one of many small ones the mid petal.
  const big = spec.sh >= 0.18;
  const petals = sym === 'bilateral' ? 5 : Math.max(3, Math.min(big ? 12 : 6, spec.petals || 5));
  if (shape === 'tubular') return petalTint(_buildFloret(Math.min(5, petals), shape, sym));   // 15-florets.js
  return lifelikeFloret(petals, shape, sym, big ? 2 : 1);                                     // 15g-petals.js
}

// `spec`: {arch, petals, shape, sym, sh, has, aspect, centre}. `aspect` is the card's
// width over its height as it is placed: a flower built round in the card's
// frame would be drawn as tall or as flat as the card is, so each is made
// taller by it here and comes out round.
const _CLUSTER_GEOS = new Map();
function clusterKey(spec) {
  return [spec.arch, spec.petals, spec.shape || '', spec.sym || '', spec.sh, spec.has, spec.centre || '',
          Math.round(Math.log2(Math.max(0.05, spec.aspect || 1)) * 4), QUALITY].join('|');
}
function clusterGeometry(spec) {
  const key = clusterKey(spec);
  let geo = _CLUSTER_GEOS.get(key);
  if (geo) return geo;
  const q = Math.max(1, Math.min(2, QUALITY));
  const pos = [], col = [], idx = [];
  const green = new THREE.Color(STALK_GREEN);
  let k = 0;
  for (let i = 0; i < key.length; i++) k = (k * 31 + key.charCodeAt(i)) >>> 0;
  const rnd = () => ((k = (k * 1664525 + 1013904223) >>> 0) / 4294967296);
  // The card's aspect, to its key's step, so one geometry serves the plants
  // that share it.
  const asp = Math.pow(2, Math.round(Math.log2(Math.max(0.05, spec.aspect || 1)) * 4) / 4);
  const catkin = (spec.petals || 0) < 3 && spec.shape !== 'tubular';
  const m = new THREE.Matrix4(), fix = new THREE.Matrix4().makeScale(1, asp, 1);
  const qt = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3();
  const p3 = new THREE.Vector3(), s3 = new THREE.Vector3(), v = new THREE.Vector3();
  // A part: `own` a colour it keeps (a stalk's green, a recorded centre), or
  // null to take the flower's.
  const add = (g, mat, own, shade) => {
    const P = g.attributes.position, C = g.attributes.color, b = pos.length / 3;
    for (let i = 0; i < P.count; i++) {
      v.fromBufferAttribute(P, i).applyMatrix4(mat);
      pos.push(v.x, v.y, v.z);
      const c = (C ? C.getX(i) : 1) * shade;
      if (own) col.push(own.r * c, own.g * c, own.b * c, 0);
      else col.push(c, (C ? C.getY(i) : 1) * shade, (C ? C.getZ(i) : 1) * shade, 1);
    }
    if (g.index) for (const j of g.index.array) idx.push(b + j);
    else for (let j = 0; j < P.count; j++) idx.push(b + j);
  };
  const place = (f, geoF, own, shade, turn) => {
    d.set(f.ax, f.ay, f.az).normalize();
    qt.setFromUnitVectors(up, d);
    if (turn) qt.multiply(new THREE.Quaternion().setFromAxisAngle(up, turn));
    m.compose(p3.set(f.x, f.y, f.z), qt, s3.set(f.size, f.size, f.size)).premultiply(
      new THREE.Matrix4().makeTranslation(-f.x, -f.y, -f.z)).premultiply(fix).premultiply(
      new THREE.Matrix4().makeTranslation(f.x, f.y, f.z));
    add(geoF, m, own, shade);
  };
  if (spec.arch === 'solitary' || spec.arch === 'head') {
    // One flower, as large as the card: the fine petal, and its centre.
    const one = lifelikeFloret(Math.max(1, Math.min(34, spec.petals || 5)), spec.shape || 'oval',
                               spec.sym === 'bilateral' ? 'bilateral' : 'radial', 2);
    const f = { x: 0, y: 0.5, z: 0, ax: 0, ay: 0, az: 1, size: 0.94 };
    place(f, one, null, 1, 0);
    // Its centre in the colour the catalogue records for it; with none
    // recorded, the flower's own, a shade deeper.
    const centre = spec.centre ? new THREE.Color(spec.centre) : null;
    add(lifelikeDisc(spec.arch, spec.sym, 2, spec.petals), m, centre, centre ? 1 : 0.72);
  } else if (catkin && spec.arch === 'spike') {
    // A catkin: one soft lumpy column, no petals to draw.
    const hw = Math.max(0.1, Math.min(0.2, spec.sh * 1.6)), rings = 9, seg = 7, b = 0;
    for (let r = 0; r <= rings; r++) {
      const y = 0.04 + 0.92 * r / rings, w = hw * Math.sin(Math.PI * Math.min(1, 0.15 + y));
      for (let s = 0; s < seg; s++) {
        const a = (s / seg) * Math.PI * 2 + r * 0.45, bump = 1 + 0.22 * (((r + s) & 1) ? 1 : -0.5);
        pos.push(Math.cos(a) * w * bump, y, Math.sin(a) * w * bump);
        const c = 0.78 + 0.3 * rnd();
        col.push(c, c, c, 1);
      }
    }
    for (let r = 0; r < rings; r++) {
      for (let s = 0; s < seg; s++) {
        const a = b + r * seg + s, c = b + r * seg + (s + 1) % seg;
        idx.push(a, a + seg, c, c, a + seg, c + seg);
      }
    }
  } else {
    const n = clusterFlorets(spec.arch, spec.sh, spec.has, NEAR_BLOOMS.florets[q]);
    const plan = clusterPlan(spec.arch, n, spec.sh, rnd);
    // Fewer flowers than would cover it are each drawn larger, so the cluster
    // is as full: a goldenrod's plume holds hundreds, and forty-eight at
    // their own size were a scatter of dots.
    const full = clusterFlorets(spec.arch, spec.sh, spec.has, 1e6);
    const gain = Math.min(FLORET_GAIN_MAX, Math.sqrt(Math.max(1, full / n)));
    for (const f of plan) f.size *= gain;
    const floret = catkin ? null : _clusterFloret(spec);
    const bud = new THREE.OctahedronGeometry(0.34, 0);
    bud.scale(0.7, 1.25, 0.7); bud.translate(0, 0.3, 0);
    const puff = new THREE.OctahedronGeometry(0.45, 0);
    let top = 0;
    for (const f of plan) {
      top = Math.max(top, f.y);
      const shade = 0.86 + 0.24 * rnd();
      if (f.bud) place(f, bud, null, 0.74 * shade, 0);
      else if (catkin) place(f, puff, null, shade, rnd() * 6.283);
      else place(f, floret, null, shade, rnd() * 6.283);
    }
    // The axis the flowers stand on, and a stalk to each where they stand off
    // it: thin three-sided threads, in their own green.
    const thread = (a, b, w) => {
      const base = pos.length / 3;
      for (const [e, r] of [[a, w], [b, w * 0.6]]) {
        for (let s = 0; s < 3; s++) {
          const an = s * 2.0944;
          pos.push(e[0] + Math.cos(an) * r, e[1], e[2] + Math.sin(an) * r);
          col.push(green.r, green.g, green.b, 0);
        }
      }
      for (let s = 0; s < 3; s++) {
        const s2 = (s + 1) % 3;
        idx.push(base + s, base + 3 + s, base + s2, base + s2, base + 3 + s, base + 3 + s2);
      }
    };
    const flat = spec.arch === 'corymb' || spec.arch === 'umbel';
    const w = Math.max(0.004, Math.min(0.018, spec.sh * 0.1));
    if (flat) {
      thread([0, 0, 0], [0, 0.3, 0], w * 1.4);
      const rays = Math.min(plan.length, 14), step = Math.max(1, Math.floor(plan.length / rays));
      for (let i = 0; i < plan.length; i += step) {
        const f = plan[i];
        thread([0, 0.3, 0], [f.x, f.y - 0.02, f.z], w * 0.7);
      }
    } else if (spec.arch !== 'cyme') {
      thread([0, 0, 0], [0, Math.min(0.98, top + 0.02), 0], w * 1.4);
      if (spec.arch === 'raceme' || spec.arch === 'panicle') {
        for (const f of plan) thread([0, f.y - 0.03, 0], [f.x, f.y, f.z], w * 0.5);
      }
    } else {
      thread([0, 0, 0], [0, 0.3, 0], w * 1.4);
    }
  }
  geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  _CLUSTER_GEOS.set(key, geo);
  return geo;
}

// Lit as a petal is (15-florets.js). A vertex whose colour's fourth component
// is 0 keeps its own colour (a stalk's green) and does not take the flower's,
// which reaches every other vertex as the instance's.
let _CLUSTER_MAT = null;
function clusterMaterial() {
  if (_CLUSTER_MAT) return _CLUSTER_MAT;
  const mat = new THREE.MeshStandardMaterial({
    roughness: 0.55, metalness: 0.0, side: THREE.DoubleSide, vertexColors: true });
  mat.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader.replace(
      '#include <color_vertex>',
      ['#include <color_vertex>',
       '#ifdef USE_COLOR_ALPHA',
       '  if ( color.a < 0.5 ) vColor.xyz = color.rgb;',
       '  vColor.a = 1.0;',
       '#endif'].join('\n'));
    if (typeof applyLeafLight === 'function') applyLeafLight(shader, PETAL_TRANSLUCENCY);
    applyWindShader(shader, 0, 1, 'bends');        // on its shoot, as its card is (15b-anchors.js, V5.44)
  };
  mat.customProgramCacheKey = () => 'cluster';
  return (_CLUSTER_MAT = mat);
}

// ── the cards that may become flowers ───────────────────────────────────────

// {group, cards: [{mesh, i, spec, x, y, z}], shown: Set, at: [{mesh, slot}],
//  pools: Map(key → InstancedMesh), last}
let _near = null;

// 15c-woodybloom.js hands over each card mesh it builds, with what each of
// its cards was painted from (`specs[i]`, or null for one that stays a card).
function nearBloomsRegister(mesh, specs) {
  if (!_near || _near.group !== plantsGroup) {
    _near = { group: plantsGroup, cards: [], shown: new Set(), at: new Map(), pools: new Map(), last: -1e9 };
  }
  const gone = new THREE.InstancedBufferAttribute(new Float32Array(mesh.count), 1);
  gone.setUsage(THREE.DynamicDrawUsage);
  mesh.geometry.setAttribute('aGone', gone);
  mesh.userData.specs = specs;                        // (an insect sits on one of its flowers: 21g-seats.js)
  const m = new THREE.Matrix4(), v = new THREE.Vector3();
  for (let i = 0; i < mesh.count; i++) {
    if (!specs[i]) continue;
    mesh.getMatrixAt(i, m);
    v.setFromMatrixPosition(m);
    _near.cards.push({ mesh, i, spec: specs[i], key: clusterKey(specs[i]), x: v.x, y: v.y, z: v.z });
  }
}

const _nbM = new THREE.Matrix4(), _nbC = new THREE.Color(), _nbF = new THREE.Vector3();
const NEAR_RIDES = ['aHost', 'aAt'];     // whose plant each is on, which its flowers take over from its card

// From the loop, each frame (08-modes.js, typeof-guarded: this chunk loads
// after the loop starts). Chooses every NEAR_BLOOMS.every ms; between, only
// copies each shown cluster's card's matrix, so a leaning or growing plant's
// flowers go with it.
function stepNearBlooms(t) {
  const N = _near;
  if (!N || N.group !== plantsGroup) { _near = null; return; }
  if (!N.cards.length) return;
  const q = Math.max(0, Math.min(2, QUALITY));
  if (t - N.last >= NEAR_BLOOMS.every) {
    N.last = t;
    const reach = (typeof STYLISED !== 'undefined' && STYLISED) ? 0 : NEAR_BLOOMS.reach[q];
    const e = camera.position, d2 = new Float32Array(N.cards.length);
    // What is in front of the eye counts as it is; what is beside or behind
    // it as BESIDE times as far: inside a shrub of five hundred clusters the
    // nearest hundred are all round the head, and the ones looked at were
    // left as cards.
    camera.getWorldDirection(_nbF);
    for (let i = 0; i < N.cards.length; i++) {
      const c = N.cards[i], dx = c.x - e.x, dy = c.y - e.y, dz = c.z - e.z;
      const dd = dx * dx + dy * dy + dz * dz, along = dx * _nbF.x + dy * _nbF.y + dz * _nbF.z;
      d2[i] = along > 0 && along * along > NEAR_BLOOMS.cone * dd ? dd : dd * NEAR_BLOOMS.beside;
    }
    const pick = reach > 0 ? nearChoice(d2, N.shown, reach, NEAR_BLOOMS.keep, NEAR_BLOOMS.most[q]) : [];
    const now = new Set(pick);
    let same = now.size === N.shown.size;
    if (same) for (const i of now) if (!N.shown.has(i)) { same = false; break; }
    if (!same) {
      // The cards coming back, and the ones going.
      const touched = new Set();
      for (const i of N.shown) {
        if (now.has(i)) continue;
        const c = N.cards[i];
        c.mesh.geometry.attributes.aGone.setX(c.i, 0); touched.add(c.mesh);
      }
      for (const pool of N.pools.values()) pool.count = 0;
      N.at.clear();
      for (const i of pick) {
        const c = N.cards[i], key = c.key;
        let pool = N.pools.get(key);
        if (!pool) {
          pool = new THREE.InstancedMesh(ridesOn(geoOwn(clusterGeometry(c.spec)), new Array(NEAR_BLOOMS.most[2]).fill(null)), clusterMaterial(), NEAR_BLOOMS.most[2]);
          pool.castShadow = false; pool.receiveShadow = true;
          pool.frustumCulled = false;                 // its instances move with their cards
          pool.count = 0;
          pool.userData.part = 'bloom_near';
          N.group.add(pool);
          N.pools.set(key, pool);
        }
        const slot = pool.count++;
        N.at.set(i, { pool, slot });
        if (c.mesh.instanceColor) { c.mesh.getColorAt(c.i, _nbC); pool.setColorAt(slot, _nbC); }
        for (const name of NEAR_RIDES) { const a = pool.geometry.attributes[name]; a.copyAt(slot, c.mesh.geometry.attributes[name], c.i); a.needsUpdate = true; }
        if (!N.shown.has(i)) { c.mesh.geometry.attributes.aGone.setX(c.i, 1); touched.add(c.mesh); }
      }
      for (const mesh of touched) mesh.geometry.attributes.aGone.needsUpdate = true;
      for (const pool of N.pools.values()) if ((pool.visible = pool.count > 0) && pool.instanceColor) pool.instanceColor.needsUpdate = true;
      N.shown = now;
    }
  }
  if (!N.shown.size) return;
  for (const [i, where] of N.at) {
    const c = N.cards[i];
    c.mesh.getMatrixAt(c.i, _nbM);
    where.pool.setMatrixAt(where.slot, _nbM);
  }
  for (const pool of N.pools.values()) if (pool.count) pool.instanceMatrix.needsUpdate = true;
}

// For a still and a probe: choose now, whatever the clock says.
function nearBloomsNow() {
  if (_near) { _near.last = -1e9; stepNearBlooms(performance.now()); }
  return _near ? { cards: _near.cards.length, shown: _near.shown.size, pools: _near.pools.size } : null;
}

if (typeof window !== 'undefined') {
  window.nearBloomsRegister = nearBloomsRegister;
  window.stepNearBlooms = stepNearBlooms;
  window.nearBloomsNow = nearBloomsNow;
  window.clusterGeometry = clusterGeometry;
}
if (typeof module !== 'undefined') module.exports = { clusterPlan, clusterFlorets, nearChoice, NEAR_BLOOMS, BUD_SHARE };

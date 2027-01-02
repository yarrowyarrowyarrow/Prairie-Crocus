// html/scene3d/02m-things.js — the things that stand in a yard, as they are (V5.12, F431).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// The owner, 28 December 2026: "I want the features to be improved in realism".
// Until V5.12 a bee hotel, a snag, a barrel were a few hundred triangles in flat
// colours, and nothing in the viewer could shine: a steel ring under this light,
// with nothing to reflect, is black. Now each is a model of how the thing is put
// together (html/assets/things/<id>.glb, made by tools/yard_things), and wears
// **looks**: sheets of wood, bark, steel, stone, laid at their own size, which all
// of them share (html/assets/things/<look>.webp and _n.jpg).
//
//   thingsLoad(loader)     the models, with the rest of them at boot (09-models.js)
//   thingFor(s)            what a structure is drawn with, or null: 05-flowers.js asks
//   thingsJoined(g, all)   all of a yard's into one mesh to a look (F400: what keeps a
//                          graphics card is the number of drawings)
//   thingMat(look)         one material to a look, for the session
//
// A look's pictures are asked for when something first wears it: until they come it
// is its own even colour, and at Stylised it stays so. `thingsWaiting()` is how many
// are on their way, which a still waits for (permaModelsReady).
//
// What the light does here that it does nowhere else in the viewer:
//   * a corner is dark: each point carries how much of the sky it sees, worked out by
//     rays when the model was made (its colour's fourth number);
//   * metal and varnish have a sky, a line of trees and the ground to reflect
//     (_TG_SKY): the sky's own two colours, so it follows the hour;
//   * snow lies on whatever faces up and sees the sky, a little thick, and not on what hangs on a
//     wall, under its eaves (`dry`). A doorstep is swept (doorSteps, for 02j-snow.js).

const THINGS = { told: null, made: new Map(), mats: {}, waiting: 0, come: new Map() };
const _TG_AT = './assets/things/';
const _TG_THICK = 0.035;                    // m of snow on a thing's top: an estimate, less than the ground's, for wind and sun

// ── the files ───────────────────────────────────────────────────────────────

function thingsLoad(loader) {
  return fetch(_TG_AT + 'things.json')
    .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then((told) => {
      if (!told || told.version !== 1) throw new Error('unknown version');
      THINGS.told = told;
      return Promise.allSettled(Object.keys(told.things).map((id) => loader.loadAsync(_TG_AT + id + '.glb').then((gltf) => {
        gltf.scene.updateMatrixWorld(true);
        const parts = [];
        gltf.scene.traverse((o) => { if (o.isMesh) parts.push(_tgPart(o)); });
        THINGS.made.set(id, parts);
      }).catch((e) => console.info('[things] ' + id + ' skipped: ' + e.message))));
    });
}

// A mesh of a file as plain numbers: they are packed small in it, and are moved about here.
function _tgPart(o) {
  const g = o.geometry, P = g.attributes.position, N = g.attributes.normal, T = g.attributes.uv, C = g.attributes.color, n = P.count;
  const m = o.matrixWorld.elements, big = (o.userData && o.userData.uv) || 1, part = { look: o.userData.look || o.name, group: o.userData.group || '', n: n,
    pos: new Float32Array(3 * n), nor: new Float32Array(3 * n), uv: new Float32Array(2 * n), col: new Uint8Array(4 * n), idx: new Uint32Array(g.index.array) };
  for (let i = 0; i < n; i++) {
    part.pos[3 * i] = P.getX(i) * m[0] + m[12]; part.pos[3 * i + 1] = P.getY(i) * m[5] + m[13]; part.pos[3 * i + 2] = P.getZ(i) * m[10] + m[14];
    part.nor[3 * i] = N.getX(i); part.nor[3 * i + 1] = N.getY(i); part.nor[3 * i + 2] = N.getZ(i);
    part.uv[2 * i] = T.getX(i) * big; part.uv[2 * i + 1] = T.getY(i) * big;
    for (let k = 0; k < 4; k++) part.col[4 * i + k] = C.array[(C.data ? C.data.stride : 4) * i + k];
  }
  return part;
}

// ── what a structure is drawn with ──────────────────────────────────────────

// [{part, at: Matrix4, along}] for the record `s`, in the scene's own axes; null for what
// has no such model. `along`: how much longer it is than it was made, for a grain that runs
// along x to stay the size it is.
const _TG_SETTLED = 0.007;                                  // what stands on a lawn has sunk in a little
function thingFor(s) {
  const spec = THINGS.told && s && THINGS.told.things[s.struct_id], parts = spec && THINGS.made.get(s.struct_id);
  if (!parts) return null;
  if (spec.scale === 'wall') return _tgOnWall(s, spec, s.struct_id === 'door' && typeof doorOnHouse === 'function' && doorOnHouse(s) ? doorFaces(parts) : parts);
  const stand = new THREE.Matrix4().makeRotationY(s.bearing_deg != null ? (90 - s.bearing_deg) * Math.PI / 180 : 0);
  stand.setPosition(s.x, thingFoot(s, lastTerrain) - _TG_SETTLED, -s.y);
  const kx = Math.max(0.05, (s.size_m || spec.size_m) / spec.size_m), kz = spec.width_m && s.width_m ? Math.max(0.05, s.width_m / spec.width_m) : kx;
  // (What does not wear its roof's look is under that roof: no snow comes there.)
  const out = [], put = (part, m, along) => out.push({ part: part, at: stand.clone().multiply(m), along: along || 1, id: s.struct_id, dry: spec.roof && part.look !== spec.roof ? 1 : 0 });
  if (spec.scale === 'bench') {
    // Its slats are as long as the bench is; its iron ends are what they are, and past 2.2 m there is a third.
    const L = Math.max(0.8, s.size_m || spec.size_m), k = L / spec.size_m, d = Math.max(0.4, s.width_m || spec.width_m) / spec.width_m, off = (L - spec.size_m) / 2;
    for (const p of parts) {
      const to = { slats: [0, k], left: [-off, 1], right: [off, 1], third: L > 2.2 ? [0, 1] : null }[p.group];
      if (to) put(p, new THREE.Matrix4().makeScale(to[1], 1, d).setPosition(to[0], 0, 0), to[1]);
    }
    return out;
  }
  if (spec.scale === 'frame') { _tgFrame(s, spec, parts, put); return out; }
  // The fire ring is as wide as it is drawn, and as high as they are made.
  const big = new THREE.Matrix4().makeScale(kx, spec.scale === 'uniform' ? kx : 1, kz);
  for (const p of parts) put(p, big);
  return out;
}

// What is built of posts and beams (V5.21: a pergola, a cabana) is as long and as wide as the owner says, and its boards are
// still boards: a post goes with its corner, a beam is a longer beam, and the rafters are laid as far apart as they were.
// A part's group says which (tools/yard_things/shelter.py): a letter for the way along, one for the way across, and a number
// where one is chosen of several.
function _tgFrame(s, spec, parts, put) {
  const size = [Math.max(1, s.size_m || spec.size_m), Math.max(1, s.width_m || spec.width_m)], off = [(size[0] - spec.size_m) / 2, (size[1] - spec.width_m) / 2], runs = new Map();
  const reach = (p, i) => { let a = Infinity, b = -Infinity; for (let v = 0; v < p.n; v++) { a = Math.min(a, p.pos[3 * v + 2 * i]); b = Math.max(b, p.pos[3 * v + 2 * i]); } return [(a + b) / 2, (b - a) / 2]; };
  for (const p of parts) {
    const name = p.group.slice(0, 2), k = [1, 1], to = [0, 0];
    if (name[0] === 't' && !(size[0] > spec.third)) continue;
    let often = -1;
    for (let i = 0; i < 2; i++) {
      const c = name[i];
      if (c === 'l' || c === 'b') to[i] = -off[i];
      else if (c === 'r' || c === 'f') to[i] = off[i];
      else if (c === 'n') often = i;
      else if (c === (i ? 'z' : 'x')) { const [mid, half] = p.reach && p.reach[i] || (p.reach = [reach(p, 0), reach(p, 1)])[i]; k[i] = (half + off[i]) / half; to[i] = mid * (1 - k[i]); }
    }
    if (often < 0) { put(p, new THREE.Matrix4().makeScale(k[0], 1, k[1]).setPosition(to[0], 0, to[1]), k[0] !== 1 ? k[0] : k[1]); continue; }
    if (!runs.has(name)) runs.set(name, { often, k, to, all: [] });
    const all = runs.get(name).all, n = +p.group.slice(2); (all[n] = all[n] || []).push(p);
  }
  for (const { often: i, k, to, all } of runs.values()) {
    const at = all.map((ps) => reach(ps[0], i)[0]), from = at[0] - off[i], run = at[at.length - 1] + off[i] - from, each = (at[at.length - 1] - at[0]) / (at.length - 1), n = Math.max(1, Math.round(run / each));
    for (let j = 0; j <= n; j++) for (const p of all[j % all.length]) { const by = to.slice(); by[i] = from + run * j / n - at[j % all.length]; put(p, new THREE.Matrix4().makeScale(k[0], 1, k[1]).setPosition(by[0], 0, by[1]), k[1 - i]); }
  }
}

// What is on a house's wall stands at its face, out along +z.
function _tgOnWall(s, spec, parts) {
  const f = (s.facing_deg != null ? s.facing_deg : 0) * Math.PI / 180, ox = Math.sin(f), oy = Math.cos(f), back = (s.width_m || 0.3) / 2;
  const wx = s.x - ox * back, wy = s.y - oy * back, deck = s.struct_id === 'door' && s.facing_deg != null && typeof deckFloorAt === 'function' ? deckFloorAt([wx, wy, ox, oy], lastTerrain) : null;
  const g0 = deck === null ? groundHeightAt(wx, wy, lastTerrain) : deck - 0.165;
  if (deck !== null) parts = parts.filter((p) => p.look !== 'concrete');      // on a deck that stands at a height: on its floor, which is its step (V5.42)
  const stand = new THREE.Matrix4().makeRotationY(Math.atan2(ox, -oy)).setPosition(wx, g0, -wy);
  const out = [], put = (part, x, y, z, kx, ky, kz, along) => out.push({ part: part, along: along || 1, id: s.struct_id, dry: 1,
    at: stand.clone().multiply(new THREE.Matrix4().makeScale(kx || 1, ky || 1, kz || 1).setPosition(x || 0, y || 0, z || 0)) });
  if (s.struct_id === 'door') {
    // As wide as it is drawn: its leaf and what goes across it are stretched, its casing and its lock are not.
    const W = Math.max(0.6, s.size_m || spec.size_m), k = W / spec.size_m, off = (W - spec.size_m) / 2;
    for (const p of parts) put(p, { left: -off, right: off, lock: off }[p.group] || 0, 0, 0, p.group === 'leaf' ? k : p.group === 'over' ? (W + 0.3) / (spec.size_m + 0.3) : 1);
  } else if (s.struct_id === 'downspout') {
    // Up to the eavestrough over this wall (V4.15, _EAVES), its head bent out under it; on a wall
    // with none, straight up to three quarters of the building's height.
    const eave = _eaveOver(wx, wy), top = eave ? Math.max(1.2, eave.h - g0 - 0.02) : Math.max(2.4, (s.wall_h_m || 3) * 0.75);
    const low = 0.27, high = eave ? top - 0.42 : top, tall = high - low;
    for (const p of parts) {
      if (p.group === 'pipe') put(p, 0, low * (1 - tall), 0, 1, tall, 1, tall);
      else if (p.group === 'foot') put(p);
      else if (p.group === 'head') { if (eave) put(p, 0, high, 0.04 * (1 - eave.d / 0.45), 1, 1, eave.d / 0.45); }
      else if (p.group === 'strap') for (let i = 0, n = Math.max(2, Math.round(tall / 1.1)); i < n; i++) put(p, 0, low + 0.22 + (tall - 0.44) * i / (n - 1), 0);
    }
  } else for (const p of parts) put(p);
  return out;
}

// The ring round each door's step, which people keep clear of snow: its own size and a boot's width.
function doorSteps(sc) {
  return (typeof doorwaysKept === 'function' ? doorwaysKept(sc) : []).concat((sc.structures || []).filter((s) => s.struct_id === 'door').flatMap((s) => {
    const f = (s.facing_deg || 0) * Math.PI / 180, ox = Math.sin(f), oy = Math.cos(f), back = (s.width_m || 0.3) / 2, w = Math.max(0.6, s.size_m || 0.9) / 2 + 0.3;
    if (typeof deckFloorAt === 'function' && deckFloorAt([s.x - ox * back, s.y - oy * back, ox, oy], sc.terrain || null) !== null) return [];      // (up on a deck)
    return [[[-0.05, -w], [1.15, -w], [1.15, w], [-0.05, w]].map(([out, side]) => [s.x + ox * (out - back) + oy * side, s.y + oy * (out - back) - ox * side])];
  }));
}

// A rock garden's rocks, `[x, y, r]` each (src/scene_kinds.py), as one mesh, or null before their
// shapes are there: six boulders, four cobbles and four pebbles, every one turned, sized and bedded in by where
// it lies, and of its own stone. Null, too, for no rocks.
const _TG_STONE = [[1, 1, 1], [1.12, 1.08, 1.02], [0.82, 0.82, 0.84], [1.16, 1.02, 0.9], [0.93, 0.95, 0.97], [1.05, 0.93, 0.85], [0.7, 0.71, 0.72], [1.24, 1.2, 1.12]];
function rocksLaid(group, rocks, terrain) {
  const set = QUALITY > 0 && THINGS.made.get('rocks'), of = {};
  if (!set || !rocks.length) return null;
  for (const p of set) (of[p.group[0]] = of[p.group[0]] || []).push(p);
  const all = rocks.map(([x, y, r]) => {
    const rng = mulberry32((Math.round(x * 100) * 7919) ^ Math.round(y * 100)), kind = of[r > 0.19 ? 'b' : r > 0.075 ? 'c' : 'd'], part = kind[Math.floor(rng() * kind.length)], s = 2 * r / 0.92, tall = s * (0.78 + rng() * 0.34);
    const g = groundHeightAt(x, y, terrain), lean = (rng() - 0.5) * 0.3;
    const at = new THREE.Matrix4().makeTranslation(x, g + tall * (0.01 + 0.09 * rng()), -y).multiply(new THREE.Matrix4().makeRotationY(rng() * Math.PI * 2)).multiply(new THREE.Matrix4().makeRotationX(lean)).multiply(new THREE.Matrix4().makeScale(s * (0.94 + rng() * 0.12), tall, s * (0.94 + rng() * 0.12)));
    return { part, at, along: 1, id: 'rocks', size: s, tone: _TG_STONE[Math.floor(rng() * _TG_STONE.length)], foot: [g, 0.3 * tall] };
  });
  return thingsJoined(group, all)[0];
}

// A wall is topped with flat stones, each a hand over its two faces' edge and as long as they came
// (V5.12). They lie within the height it was given: null, and the wall goes on to its top, before
// their shapes are there. `walls`: [[points, height, width]].
const COPING_M = 0.055;
function copingLaid(group, walls, terrain) {
  const set = QUALITY > 0 && (THINGS.made.get('rocks') || []).filter((p) => p.group[0] === 's'), all = [];
  if (!set || !set.length || !walls.length) return null;
  const lay = (rng, x, y, g, h, w, long, turn) => {
    const part = set[Math.floor(rng() * set.length)], thick = 0.92 + 0.16 * rng();
    all.push({ part, along: long / 0.5, id: 'wall', tone: wallTone(rng), foot: [-1e3, 1],
      at: new THREE.Matrix4().makeTranslation(x, g + h - COPING_M / 2 - 0.003, -y).multiply(turn).multiply(new THREE.Matrix4().makeRotationY((rng() < 0.5 ? Math.PI : 0) + (rng() - 0.5) * 0.02)).multiply(new THREE.Matrix4().makeRotationX((rng() - 0.5) * 0.02)).multiply(new THREE.Matrix4().makeScale(long / 0.5, thick * COPING_M / 0.062, (w + 0.06) / 0.26)) });
  };
  for (const [pts, h, w] of walls) {
    const n = pts.length - 1, shut = n > 2 && Math.hypot(pts[0][0] - pts[n][0], pts[0][1] - pts[n][1]) < 0.01, way = pts.slice(1).map((b, i) => Math.atan2(b[1] - pts[i][1], b[0] - pts[i][0])), rng = mulberry32((Math.round(pts[0][0] * 100) * 7919) ^ Math.round(pts[0][1] * 100));
    // Where it turns, one stone lies across the corner and the others come up to it: how far from the corner they start.
    const bend = pts.map((_, i) => { const a = way[i ? i - 1 : n - 1], b = way[i < n ? i : 0]; return (i && i < n) || shut ? Math.atan2(Math.sin(b - a), Math.cos(b - a)) / 2 : null; }), start = [];
    for (let i = 0; i <= n; i++) {
      const t = bend[i], [x, y] = pts[i]; if (t === null) { start.push(-0.03); continue; }
      const c = Math.max(0.35, Math.cos(t)), long = 0.36 + 0.1 * rng(); start.push(Math.max(0, long / 2 / c - (w / 2 + 0.03) * Math.abs(Math.tan(t))));
      if (i < n || !shut) lay(rng, x, y, groundHeightAt(x, y, terrain) + 0.004, h, w / c, long, new THREE.Matrix4().makeRotationY(way[i < n ? i : n - 1] - (i < n ? t : -t)));
    }
    for (let i = 0; i < n; i++) {
      const [ax, ay] = pts[i], [bx, by] = pts[i + 1], l = Math.hypot(bx - ax, by - ay), from = start[i], to = l - start[i + 1]; if (to - from < 0.12) continue;
      const cuts = [from]; while (cuts[cuts.length - 1] < to) cuts.push(cuts[cuts.length - 1] + 0.34 + 0.3 * rng());
      const k = (to - from) / (cuts[cuts.length - 1] - from), ga = groundHeightAt(ax, ay, terrain), gb = groundHeightAt(bx, by, terrain), turn = new THREE.Matrix4().makeRotationY(way[i]).multiply(new THREE.Matrix4().makeRotationZ(Math.atan2(gb - ga, l)));
      for (let c = 0; c + 1 < cuts.length; c++) { const a = from + (cuts[c] - from) * k, b = from + (cuts[c + 1] - from) * k, m = (a + b) / 2 / l; lay(rng, ax + (bx - ax) * m, ay + (by - ay) * m, ga + (gb - ga) * m, h, w, b - a + 0.016, turn); }      // (their ends are hewn and not cut: up against each other, or the lawn is seen between two)
    }
  }
  const [mesh] = thingsJoined(group, all); mesh.name = 'wall-tops';
  return mesh;
}

// All of them, one mesh to a look. userData.areas: whose each stretch of its corners is.
// `size`: how large a thing of stone is, whose grain stays what it was; `tone`: its own stone's;
// `foot`: [the ground's height, how far up from it less of the sky is seen].
// What a pane tells the windows' own glass (_hsPane, 02q-house.js): that nothing hangs behind it, how wide and high it is, and how
// far along it each point lies, in metres. Until it did, a door's three panes had a beige blind drawn right down over them.
const _TG_GLASS_M = 0.3;                                    // (its sheet's side: tools/yard_things/made.py)
function _tgPane(p, from, uv, pane, lamp) {
  let u0 = Infinity, v0 = Infinity, u1 = -Infinity, v1 = -Infinity;
  for (let i = 0; i < p.n; i++) { u0 = Math.min(u0, p.uv[2 * i]); u1 = Math.max(u1, p.uv[2 * i]); v0 = Math.min(v0, p.uv[2 * i + 1]); v1 = Math.max(v1, p.uv[2 * i + 1]); }
  for (let i = 0; i < p.n; i++) { uv[2 * (from + i)] = (p.uv[2 * i] - u0) * _TG_GLASS_M; uv[2 * (from + i) + 1] = (p.uv[2 * i + 1] - v0) * _TG_GLASS_M; pane.set([0.99, (u1 - u0) * _TG_GLASS_M, (v1 - v0) * _TG_GLASS_M, lamp], 4 * (from + i)); }
}
function thingsJoined(group, all) {
  const by = new Map(), out = [];
  for (const t of all) { if (!by.has(t.part.look)) by.set(t.part.look, []); by.get(t.part.look).push(t); }
  for (const [look, list] of by) {
    const n = list.reduce((a, t) => a + t.part.n, 0), m = list.reduce((a, t) => a + t.part.idx.length, 0);
    const pos = new Float32Array(3 * n), nor = new Float32Array(3 * n), uv = new Float32Array(2 * n), col = new Uint8Array(4 * n), dry = new Uint8Array(n), idx = n > 65535 ? new Uint32Array(m) : new Uint16Array(m), areas = [], pane = look === 'glass' ? new Float32Array(4 * n) : null;
    let v = 0, f = 0;
    for (const t of list) {
      const p = t.part, e = t.at.elements, q = new THREE.Matrix3().getNormalMatrix(t.at).elements;
      for (let i = 0; i < p.n; i++) {
        const a = 3 * i, b = 3 * (v + i), x = p.pos[a], y = p.pos[a + 1], z = p.pos[a + 2], u = p.nor[a], w = p.nor[a + 1], r = p.nor[a + 2];
        pos[b] = e[0] * x + e[4] * y + e[8] * z + e[12]; pos[b + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; pos[b + 2] = e[2] * x + e[6] * y + e[10] * z + e[14];
        const nx = q[0] * u + q[3] * w + q[6] * r, ny = q[1] * u + q[4] * w + q[7] * r, nz = q[2] * u + q[5] * w + q[8] * r, l = Math.hypot(nx, ny, nz) || 1;
        nor[b] = nx / l; nor[b + 1] = ny / l; nor[b + 2] = nz / l;
        uv[2 * (v + i)] = p.uv[2 * i] * t.along * (t.size || 1); uv[2 * (v + i) + 1] = p.uv[2 * i + 1] * (t.size || 1);
      }
      col.set(p.col, 4 * v); if (t.dry) dry.fill(255 * t.dry, v, v + p.n);
      if (t.tone) for (let i = v; i < v + p.n; i++) {
        for (let k = 0; k < 3; k++) col[4 * i + k] = Math.min(255, col[4 * i + k] * t.tone[k]);
        const up = Math.min(1, Math.max(0, (pos[3 * i + 1] - t.foot[0]) / t.foot[1])); col[4 * i + 3] *= 0.45 + 0.55 * up * (2 - up);
      }
      for (let i = 0; i < p.idx.length; i++) idx[f + i] = p.idx[i] + v;
      if (pane) _tgPane(p, v, uv, pane, /door$/.test(t.id) ? 0.25 : 0);      // (a hall has its lamp on by night: 02q-house.js)
      areas.push({ id: t.id, group: p.group, from: v, to: v + p.n });
      v += p.n; f += p.idx.length;
    }
    const geo = new THREE.BufferGeometry(); if (pane) geo.setAttribute('aPane', new THREE.BufferAttribute(pane, 4));
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setAttribute('color', new THREE.BufferAttribute(col, 4, true)); geo.setAttribute('aDry', new THREE.BufferAttribute(dry, 1, true));
    geo.setIndex(new THREE.BufferAttribute(idx, 1));
    const mesh = new THREE.Mesh(geo, look === 'glass' && QUALITY > 0 && typeof _hsGlass === 'function' ? _hsGlass() : thingMat(look));      // (a door's panes are the windows')
    mesh.name = 'thing:' + look; mesh.userData.areas = areas;
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh); out.push(mesh);
  }
  return out;
}

// ── what they wear ──────────────────────────────────────────────────────────

function thingsWaiting() { return THINGS.waiting; }
function thingsShared() { return Object.values(THINGS.mats); }         // (what a rebuild must not free: 05-flowers.js)

function _tgDot(r, g, b, colour) {
  const t = new THREE.DataTexture(new Uint8Array([r, g, b, 255]), 1, 1);
  if (colour) t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true;
  return t;
}
function _tgPicture(file) {
  const img = new Image();
  return new Promise((yes, no) => { img.onload = () => yes(img); img.onerror = () => no(new Error('no ' + file)); img.src = _TG_AT + file; });
}
function _tgSheet(img, colour) {
  const t = new THREE.Texture(img);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = Math.min(QUALITY > 1 ? 8 : 4, renderer.capabilities.getMaxAnisotropy());
  if (colour) t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true;
  return t;
}
// What has come and is not worn yet is put on: when it has been unpacked beside the page, or at once for a
// still, which waits for nobody (05-flowers.js permaSnapshot).
function _tgWear(look) {
  const come = THINGS.come.get(look);
  if (!come) return;
  THINGS.come.delete(look);
  const own = _tgSheet(come[0], true), fine = _tgSheet(come[1], false);
  for (const key in THINGS.mats) {
    const mat = THINGS.mats[key]; if (mat.userData.look !== look || key.endsWith('|0') || mat.userData.worn) continue;
    mat.map.dispose(); mat.normalMap.dispose(); mat.map = own; mat.normalMap = fine; mat.needsUpdate = mat.userData.worn = true;
  }
}
function thingsNow() { for (const look of [...THINGS.come.keys()]) _tgWear(look); }

const _TG_SKY = `
uniform vec3 uTgZen; uniform vec3 uTgHor; uniform float uTgSnow;
varying vec3 vTgW; varying vec3 vTgN; varying float vTgDry;
vec3 tgSky( vec3 d, float r, vec3 ground ) {
  float soft = 0.05 + 0.9 * r, az = atan( d.z, d.x );
  vec3 sky = pow( mix( uTgHor, uTgZen, pow( clamp( d.y, 0.0, 1.0 ), 0.55 ) ), vec3( 2.2 ) ) * 1.05;
  float line = 0.11 + 0.045 * sin( az * 5.0 + 1.3 ) + 0.03 * sin( az * 13.0 );
  vec3 trees = vec3( 0.075, 0.09, 0.06 ) * dot( sky, vec3( 0.33 ) ) * 1.6;
  vec3 c = mix( trees, sky, smoothstep( line - 0.5 * soft, line + 0.5 * soft, d.y ) );
  return mix( ground, c, smoothstep( - 0.5 * soft, 0.5 * soft, d.y + 0.02 ) );
}
`;

// One material to a look. A second would be another drawing, and another program.
// `how`: a second patch over the first, for what is laid of a look and not built of it (02t-laid.js `_TG_HOW`).
function thingMat(look, how) {
  const plain = QUALITY === 0, key = look + (how ? '|' + how : '') + (plain ? '|0' : '');
  if (THINGS.mats[key]) return THINGS.mats[key];
  const of = (THINGS.told && THINGS.told.looks[look]) || {}, mean = of.mean || [140, 130, 118];
  const mat = THINGS.mats[key] = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: of.metal || 0,
    map: _tgDot(mean[0], mean[1], mean[2], true), normalMap: _tgDot(128, 128, of.rough || 215) });
  mat.name = 'thing:' + look; mat.userData.look = look; mat.userData.thing = true;
  const also = how && _TG_HOW[how];
  if (how === 'low') { mat.polygonOffset = true; mat.polygonOffsetFactor = -2; mat.polygonOffsetUnits = -6; }
  mat.onBeforeCompile = also ? (shader) => { _tgPatch(shader); also(shader); } : _tgPatch;
  mat.customProgramCacheKey = () => 'thing' + (also ? '|' + how : '');
  const worn = plain ? null : Object.values(THINGS.mats).find((m) => m.userData.look === look && m.userData.worn), asked = Object.keys(THINGS.mats).some((k) => k !== key && THINGS.mats[k].userData.look === look && !k.endsWith('|0'));
  if (worn) { mat.map.dispose(); mat.normalMap.dispose(); mat.map = worn.map; mat.normalMap = worn.normalMap; mat.userData.worn = true; }
  if (!plain && !asked) {
    THINGS.waiting++;
    Promise.all([_tgPicture(look + '.webp'), _tgPicture(look + '_n.jpg')]).then((both) => {
      THINGS.come.set(look, both); THINGS.waiting--;
      return Promise.all(both.map((img) => img.decode())).then(() => _tgWear(look));
    }, (e) => { THINGS.waiting--; console.info('[things] ' + look + ' stays plain: ' + e.message); });
  }
  return mat;
}

function _tgPatch(shader) {
  Object.assign(shader.uniforms, { uTgSnow: SNOW_ON, uTgZen: skyU.uZenith, uTgHor: skyU.uHorizon });
  shader.vertexShader = 'attribute float aDry;\nuniform float uTgSnow;\nvarying vec3 vTgW; varying vec3 vTgN; varying float vTgDry;\n' + shader.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
vTgN = normalize( mat3( modelMatrix ) * objectNormal );
vTgDry = aDry;
transformed.y += ( 1.0 - aDry ) * uTgSnow * ${(_TG_THICK / 0.8).toFixed(4)} * smoothstep( 0.55, 0.95, vTgN.y ) * smoothstep( 0.45, 0.8, color.a );
vTgW = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;`);
  shader.fragmentShader = _TG_SKY + shader.fragmentShader
    .replace('#include <color_fragment>', 'diffuseColor.rgb *= vColor.rgb * 2.0;\nfloat tgSees = vColor.a;')
    .replace('#include <roughnessmap_fragment>', `vec4 tgFine = texture2D( normalMap, vNormalMapUv );
float roughnessFactor = roughness * tgFine.b;
float tgLies = 0.0;
if ( uTgSnow > 0.0 ) {
  float grain = fract( sin( dot( floor( vTgW.xz * 90.0 ), vec2( 12.99, 78.23 ) ) ) * 43758.5 );
  tgLies = smoothstep( 0.42, 0.66, normalize( vTgN ).y + 0.10 * ( grain - 0.5 ) + 0.16 * ( tgFine.y - 0.5 ) ) * smoothstep( 0.38, 0.62, tgSees ) * min( 1.0, uTgSnow * 1.25 ) * ( 1.0 - vTgDry );
  diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.86, 0.89, 0.93 ), tgLies );
  roughnessFactor = mix( roughnessFactor, 0.82, tgLies );
}`)
    .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = metalness * ( 1.0 - tgLies );')
    .replace('#include <normal_fragment_maps>', `vec3 mapN = vec3( tgFine.xy * 2.0 - 1.0, 0.0 ) * ( 1.0 - 0.85 * tgLies );
mapN.xy *= normalScale;
mapN.z = sqrt( max( 0.02, 1.0 - dot( mapN.xy, mapN.xy ) ) );
normal = normalize( tbn * mapN );`)
    .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
#if NUM_HEMI_LIGHTS > 0
radiance += tgSky( inverseTransformDirection( reflect( - geometryViewDir, geometryNormal ), viewMatrix ), material.roughness, hemisphereLights[ 0 ].groundColor * RECIPROCAL_PI );
#endif`)
    .replace('#include <aomap_fragment>', `reflectedLight.indirectDiffuse *= tgSees;
reflectedLight.indirectSpecular *= tgSees * tgSees;
reflectedLight.directDiffuse *= smoothstep( 0.02, 0.55, tgSees );
reflectedLight.directSpecular *= smoothstep( 0.1, 0.6, tgSees );`);
}

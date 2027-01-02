// html/scene3d/02c-site.js — the yard itself: what the ground is, the lines on
// it, the street beside it and the houses on it (V3.45, F262).
//
// The V3.43 review's findings 2 and 3: nothing drawn on the ground reached the
// 3D preview. A bed, mulch, a lawn, a path, a patio and a pond were all the one
// meadow texture that ran to the horizon; a fence or a hedge was not there; the
// street was not there; a house was a tan box. This chunk draws what
// src/scene_site.py decides (scene.ground / surfaces / lines / street, and a
// roof hint on each building): it decides nothing itself.
//
// Three rules, each somebody's lesson:
//   * TEXTURE, NEVER GEOMETRY (V2.29). A surface is a flat polygon with a quiet
//     procedural texture. No blades of grass, no chips of mulch: invented
//     ground cover "muddles the real plants from these fake ones".
//   * WHAT IS NOT THE DESIGN IS QUIET. The ground outside the outline is a lawn
//     paler than the yard's own (the owner, 26 December 2026; until V4.97 it was
//     bare and pale, their D3), with nothing on it nobody recorded; houses are
//     massing with windows by rule (V4.15, the owner's YD4), and no colour
//     nobody recorded.
//   * ANYTHING LYING ON THE GROUND ASKS THE GROUND (V3.04; groundHeightAt since
//     V3.73, terrainHeightAt being what stands on a raised bed). A surface is
//     cut finer where there is terrain, so it follows a slope instead of
//     cutting through it. tests/test_slope_render.py reads it back.
//
//   * A DRAWN SURFACE IS PAINT (V4.76). It is laid over the ground before
//     anything stands on it and writes no depth, so it cannot hide what grows in
//     it. Until then a bed was drawn last and wrote its depth where its pull had
//     put it, three pixels toward the eye: three pixels of the foot of every
//     plant in it were covered from any distance, and a bed of pussytoes and
//     strawberries was bare earth from eight metres on.
//
// Loaded straight after 02-plants.js, whose buildBoundary and buildBuildings
// moved here (that file was at 687 of its 700 lines). Nothing here runs per
// frame: everything is built once per scene push.

// ── looks ───────────────────────────────────────────────────────────────────
// One quiet tileable texture per look, painted the way the meadow is. `tile`
// is the metres one repeat covers; `rank` orders overlapping surfaces (a path
// lies over a bed, which lies over the lawn).
// src/scene_site.py:KINDS is the list of kinds; a test keeps the two equal.
const SURFACE_LOOK = {
  lawn:         { rank: 1, tile: 5, base: '#7c9c62', soft: true, turns: true,
                  blobs: [[44, 14, 30, ['134,164,104', '108,142,88'], 0.14, 0.22]],
                  specks: [360, 'rgba(84,116,70,0.4)', 0.5, 1.0],
                  // Just out from under the snow: tan, with green coming.
                  asleep: { base: '#a9a67c',
                    blobs: [[44, 14, 30, ['176,170,124', '140,150,100'], 0.14, 0.22]],
                    specks: [360, 'rgba(120,112,78,0.4)', 0.5, 1.0] } },
  meadow:       { rank: 2, tile: 7, soft: true, turns: true, meadow: 0xffffff },
  young_meadow: { rank: 2, tile: 7, soft: true, turns: true, meadow: 0xe9e6c4 },
  seeded:       { rank: 3, tile: 3, base: '#b39a6e', soft: true,
                  blobs: [[30, 8, 20, ['150,126,90', '196,176,128'], 0.14, 0.2]],
                  specks: [500, 'rgba(232,214,160,0.5)', 0.4, 1.2] },
  bed:          { rank: 3, tile: 3, base: '#574b40', soft: true,
                  blobs: [[34, 10, 24, ['74,64,54', '64,55,46'], 0.16, 0.2]],
                  specks: [520, 'rgba(38,30,22,0.5)', 0.5, 1.3] },
  mulch:        { rank: 3, tile: 2.5, base: '#7b5b41', soft: true,
                  blobs: [[30, 8, 18, ['104,76,52', '136,100,70'], 0.18, 0.2]],
                  specks: [700, 'rgba(60,42,28,0.55)', 0.7, 1.9] },
  water:        { rank: 4, tile: 6, base: '#5d90b8', rough: 0.22,
                  blobs: [[18, 20, 46, ['112,160,200', '78,124,170'], 0.1, 0.12]] },
  path:         { rank: 5, tile: 2, base: '#bbb09c', hard: true,
                  blobs: [[20, 8, 18, ['172,162,144', '200,192,176'], 0.14, 0.16]],
                  specks: [800, 'rgba(120,112,98,0.5)', 0.4, 1.1] },
  patio:        { rank: 6, tile: 2.4, base: '#aab0b3', hard: true, joints: 4,
                  blobs: [[16, 20, 40, ['156,162,166', '186,190,192'], 0.12, 0.14]] },
  // V3.72: kinds the palette draws that had only a model before. Plain and
  // honest until V3.73 draws each at its outline.
  rock:         { rank: 3, tile: 2.5, base: '#a59a8c', hard: true,
                  blobs: [[26, 6, 16, ['140,132,122', '186,178,166'], 0.3, 0.4]],
                  specks: [600, 'rgba(96,88,78,0.5)', 0.6, 1.6] },
  rain_garden:  { rank: 3, tile: 3, base: '#5c5a3e', soft: true,
                  blobs: [[30, 8, 20, ['88,104,62', '70,84,54'], 0.2, 0.26]],
                  specks: [420, 'rgba(120,146,84,0.5)', 0.5, 1.4] },
  // V3.79 (F256): leaves left over winter, over a bed or under a tree, and a
  // patch of bare soil for ground-nesting bees.
  leaves:       { rank: 4, tile: 2.2, base: '#8a5a32', soft: true,
                  blobs: [[34, 6, 16, ['168,104,52', '122,78,40'], 0.3, 0.4]],
                  specks: [520, 'rgba(196,140,70,0.55)', 0.8, 2.2] },
  bare:         { rank: 4, tile: 3, base: '#a88e6c', soft: true,
                  blobs: [[24, 10, 22, ['150,126,98', '186,162,128'], 0.16, 0.2]],
                  specks: [300, 'rgba(110,90,66,0.5)', 0.4, 1.0] },
  deck:         { rank: 6, tile: 1.4, base: '#9c7a5b', hard: true, pattern: 'boards',
                  blobs: [[16, 14, 30, ['132,102,74', '170,136,104'], 0.12, 0.16]] },
  custom:       { rank: 7, tile: 1, soft: true },   // the person's own colour
  // Not surfaces of the design: the ground where nothing is recorded, which is a
  // quiet lawn (V4.97), and the street. Under everything.
  quiet_lawn:   { rank: 0, tile: 9, base: '#a9bc88', soft: true, turns: true, open: true,
                  blobs: [[26, 24, 56, ['158,178,124', '186,200,152'], 0.12, 0.14]],
                  asleep: { base: '#c2bd9a',
                    blobs: [[26, 24, 56, ['186,182,146', '172,176,138'], 0.12, 0.14]] } },
  sidewalk:     { rank: 0, tile: 1.5, base: '#d6d4cc', hard: true, joints: 1 },
  road:         { rank: 0, tile: 4, base: '#a9a9a5', hard: true,
                  specks: [400, 'rgba(120,120,116,0.4)', 0.4, 1.0] },
};
const _SITE_LIFT_M = 0.004;      // per rank, over the ground
const GROUND_ORDER = -20;        // drawn first: the ground,
const SITE_ORDER = -10;          // then what is painted on it, by rank, a raised bed's soil last,
const _SITE_UP = 8;              // and then all that stands
// How many pixels toward the eye a surface is tried against the ground: it lies
// where the ground lies (V5.13), 2 cm over it and less, and far off a card's depth
// cannot tell the two. Nothing but the ground is there to be tried.
const _SITE_PULL = 8;

function _siteTexture(look, seed) {
  const s = 256, cv = document.createElement('canvas');
  cv.width = cv.height = s;
  const g = cv.getContext('2d'), rng = mulberry32(seed);
  g.fillStyle = look.base; g.fillRect(0, 0, s, s);
  for (const [n, r0, r1, rgbs, a0, a1] of look.blobs || [])
    for (let i = 0; i < n; i++) {
      const x = rng() * s, y = rng() * s, r = r0 + rng() * (r1 - r0);
      const rgb = rgbs[rng() < 0.5 ? 0 : 1], a = a0 + rng() * (a1 - a0);
      for (const ox of [-s, 0, s]) for (const oy of [-s, 0, s]) {   // wraps
        const grd = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, r);
        grd.addColorStop(0, 'rgba(' + rgb + ',' + a.toFixed(3) + ')');
        grd.addColorStop(1, 'rgba(' + rgb + ',0)');
        g.fillStyle = grd;
        g.beginPath(); g.arc(x + ox, y + oy, r, 0, Math.PI * 2); g.fill();
      }
    }
  if (look.specks) {
    const [n, colour, r0, r1] = look.specks;
    g.fillStyle = colour;
    for (let i = 0; i < n; i++) {
      g.beginPath();
      g.arc(rng() * s, rng() * s, r0 + rng() * (r1 - r0), 0, Math.PI * 2);
      g.fill();
    }
  }
  if (look.joints) {                       // paving: joints, nothing else
    g.strokeStyle = 'rgba(96,100,102,0.55)'; g.lineWidth = 2;
    for (let i = 0; i < look.joints; i++) {
      const p = Math.round(i * s / look.joints) + 1;
      g.beginPath(); g.moveTo(p, 0); g.lineTo(p, s); g.stroke();
      g.beginPath(); g.moveTo(0, p); g.lineTo(s, p); g.stroke();
    }
  }
  if (look.pattern) sitePattern(g, look, s, rng);   // V3.73, 02d-kinds.js
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  if (THREE.SRGBColorSpace) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy() || 1);
  return t;
}

// One material per look and season, kept for the session like the ground's
// (05-flowers.js spares them from disposal through siteSharedMats).
const SITE_MATS = {};
const _LAWN_TINT = { dormant: 0xd9d2a2 };       // October: yellowing, still green
function siteSharedMats() { return Object.values(SITE_MATS); }
function _winter(month) { return seasonSnow(month); }      // 01d-season.js
// What lies under the snow of a wild landscape and shows nowhere: a wood's floors, a stream and its stones. Past the snow's own
// layer the ground is only white (02j-snow.js), and there they were lines drawn on it.
function buried(sc, s) { return _winter(sc.month) && ((SURFACE_LOOK[s.kind] || {}).wild || (s.kind === 'water' && !/^(quiet_lawn)?$/.test(openGround(sc) || ''))); }

function _sitePulled() {
  return { depthWrite: false, polygonOffset: true, polygonOffsetFactor: -_SITE_PULL,
           polygonOffsetUnits: -2 * _SITE_PULL };
}

// Asleep is its own painting, not the green one tinted (V3.46): a meadow
// from the frost until it greens up, a lawn while it is waking in spring
// (it stays green through October, yellowing a little).
function _siteAsleep(look, ground) {
  return look.meadow ? ground === 'dormant' || ground === 'waking'
    : ground === 'waking' && !!look.asleep;
}
// Which square of ground (02g-ground.js) siteMat will ask for, or null: for what
// makes them before it does (28gb-aheadground.js).
function siteSquare(kind, month) {
  const ground = seasonGround(month), swept = SNOW_SWEPT[kind], own = GROUND_LOOK[kind === 'water' ? 'shore' : kind];
  if (ground === 'snow') return swept ? GROUND_LOOK[swept.look].of : kind === 'water' ? null : 'snow';
  return !own ? null : _siteAsleep(SURFACE_LOOK[kind] || SURFACE_LOOK.custom, ground) && own.asleep || own.of;
}

// What a surface is laid as: its kind, where there is a look for it; and a drive of gravel in winter as what was ploughed (V5.37).
function layAs(s, month) {
  if (s.driven && s.kind === 'gravel' && _winter(month)) return 'gravel_drive';
  return SURFACE_LOOK[s.kind] ? s.kind : 'custom';
}

// `raised`: a raised bed's soil, which stands over what is behind it and hides
// that like any solid thing.
function siteMat(kind, month, raised) {
  const look = SURFACE_LOOK[kind] || SURFACE_LOOK.custom;
  const ground = seasonGround(month), winter = ground === 'snow', asleep = _siteAsleep(look, ground);
  // Built of its own pieces and photographed (V4.81, 02h-groundlook.js), where
  // the detail is not Stylised and the ground is not under snow.
  const real = typeof groundMaterial === 'function' && QUALITY > 0, swept = winter && typeof SNOW_SWEPT !== 'undefined' ? SNOW_SWEPT[kind] : null;
  const key = kind + (winter ? '|w' : asleep ? '|d' : '') + (raised ? '|up' : '') + (real ? '|real' + QUALITY : '');
  let mat = SITE_MATS[key];
  if (!mat) {
    const opts = { roughness: look.rough || 1, side: THREE.DoubleSide,
                   depthWrite: !!raised || !!look.open };      // which is the ground itself
    // Paint has one side: over the lip of a dip, what goes down out of sight showed through the lawn in thin lines (V5.12).
    if (!opts.depthWrite) Object.assign(opts, _sitePulled(), { side: THREE.FrontSide });
    mat = !real ? null : !winter ? (kind === 'water' && typeof waterMat === 'function' ? waterMat() : groundMaterial(kind, asleep, opts))
      : swept ? groundMaterial(swept.look, false, opts, swept.left)      // shovelled (V4.83, 02j-snow.js)
        : kind !== 'water' ? groundMaterial('snow', false, opts) : null;
    if (mat && swept && swept.tint) mat.color.setRGB(...swept.tint);
    if (mat) { /* its own square */ } else if (winter && kind === 'water') {
      Object.assign(opts, { color: 0xcbd9e4, roughness: 0.35 });      // ice
    } else if (winter) {
      // Snow lies on soft ground; a path, paving and the street are packed.
      opts.map = ensureGroundSnowMat().map; opts.roughness = 0.82;
      if (look.hard) opts.color = 0xd9dee4;
    } else if (look.meadow) {
      opts.map = (asleep ? ensureGroundDormantMat() : ensureGroundMat()).map;
    } else {
      opts.map = _siteTexture(asleep ? Object.assign({}, look, look.asleep) : look,
                              451 + look.rank * 17 + kind.length);
    }
    mat = SITE_MATS[key] = mat || new THREE.MeshStandardMaterial(opts);
    mat.userData.look = kind;
  }
  // Lawn and meadow turn with the season, as the ground always has.
  if (!winter && look.turns) {
    const tint = look.meadow ? _MEADOW_TINT : _LAWN_TINT;
    if (mat.userData.ground) groundTurn(mat, ground, kind);
    else mat.color.setHex(tint[ground] || (asleep ? 0xffffff : look.meadow || 0xffffff));
  }
  return mat;
}

// The ground where nothing is drawn: a quiet lawn round a yard (the owner, 26
// December 2026; pale until V4.97, their D3 of November), and in a walk through a
// wild community that community's own (V5.14, 02w-wildwalk.js), which is built of its
// pieces and so has none at Stylised. Null for a scene that does not say (the probes,
// the sprite gallery, anything from before V3.45): it keeps the painted meadow.
function openGround(sc) {
  const kind = sc && sc.ground, look = SURFACE_LOOK[kind];
  return look && look.open && (kind === 'quiet_lawn' || QUALITY > 0) ? kind : null;
}
function siteOpenGround(sc) {
  const kind = openGround(sc);
  return kind && !_winter(sc.month) ? siteMat(kind, sc.month) : null;
}

// ── draped polygons ─────────────────────────────────────────────────────────

// A ring ([[x, y], …], scene metres) as a mesh lying `lift` metres over the ground:
// where there is terrain, cut along the ground's own squares and lying on them
// (02n-lie.js). Until V5.13 it was cut into triangles of its own, a metre and a half
// to a side, and the ground stood through them wherever a real yard is not smooth.
function drapedShape(ring, terrain, lift, tile) {
  if (terrain && SITE_LINES) return shapedSurface(ring, terrain, lift, tile, null, true);
  const geo = new THREE.ShapeGeometry(new THREE.Shape(ring.map((p) => new THREE.Vector2(p[0], p[1]))));
  const pos = geo.attributes.position, uv = geo.attributes.uv, nor = geo.attributes.normal;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i);
    pos.setXYZ(i, x, lift, -y); uv.setXY(i, x / tile, y / tile); nor.setXYZ(i, 0, 1, 0);
  }
  return geo;
}

let _streetRun = 0;          // how far along its street a stretch begins (V4.81)
function _surfaceMesh(group, ring, kind, mat, terrain, name, lift, base) {
  if (!ring || ring.length < 3) return null;
  const look = SURFACE_LOOK[kind] || SURFACE_LOOK.custom;
  const up = _SITE_LIFT_M * (look.rank + 1) + (lift || 0);
  const has = mat.defines || {}, size = has.GD_PLACED && mat.userData.ground.uGdSize.value.x, soft = !has.GD_PLACED && has.GD_SHORE && typeof softSurface === 'function', wide = soft && (GROUND_LOOK[mat.userData.look] || {}).soft;
  const over = (r) => (!base && typeof shapesUnder === 'function' && shapesUnder(ring) ? shapedSurface(r, terrain, up, look.tile) : drapedShape(r, terrain, up, look.tile));      // V5.12: down a dip, over a mound
  const slabs = has.GD_RUN === 3 && !base ? stripSlabs(ring) : null;                  // a concrete walk that bends (V5.40)
  const lay = () => (size ? stonesLaid(ring, terrain, up, 1 / size)      // stepping stones, whole ones (V4.81)
    : typeof base === 'function' ? floorOver(ring, base, terrain, up, look.tile)       // a deck, over what was dug (V5.21)
    : soft ? softSurface(ring, terrain, up, look.tile, wide)
      : slabs ? slabsLaid(slabs, over) : over(ring));
  const mesh = new THREE.Mesh(typeof lieKept === 'function' ? lieKept(['laid', size, soft, wide, base && base.spans ? base.spans.join() : base && base.level ? 'level' : !!base, up, look.tile, !!slabs, JSON.stringify(ring)].join('|'), lay) : lay(), mat);
  if (has.GD_RUN < 3) _streetRun += groundRun(mesh.geometry, ring, _streetRun); else if (has.GD_RUN && !slabs) slabRun(mesh.geometry, ring);
  mesh.name = name;
  mesh.receiveShadow = true;
  // Of two of a rank, the one drawn on the map last lies over the other.
  mesh.renderOrder = SITE_ORDER + (lift > 0 ? _SITE_UP : look.rank) + Math.min(0.4, group.children.length * 1e-3);
  group.add(mesh);
  return mesh;
}

// A line as wide quads, one per stretch, each a polygon of its own.
function _ribbonRings(points, width) {
  const out = [], h = width / 2;
  for (let i = 0; i + 1 < points.length; i++) {
    const [ax, ay] = points[i], [bx, by] = points[i + 1];
    const len = Math.hypot(bx - ax, by - ay);
    if (len < 0.01) continue;
    const nx = -(by - ay) / len * h, ny = (bx - ax) / len * h;
    const ex = (bx - ax) / len * h, ey = (by - ay) / len * h;   // closes a bend
    out.push([[ax - ex + nx, ay - ey + ny], [bx + ex + nx, by + ey + ny],
              [bx + ex - nx, by + ey - ny], [ax - ex - nx, ay - ey - ny]]);
  }
  return out;
}

// ── lines: fences and hedges ────────────────────────────────────────────────

// A box from (ax, ay) to (bx, by), standing `up` metres over the ground at its
// two ends and leaning with the slope between them. `top` narrows its top to
// that share of its width: a clipped hedge is not a wall.
// `on(x, y, terrain)`: what it stands over, where that is not the ground (a fence hands its boards' number in that place).
function _boxBetween(ax, ay, bx, by, terrain, up, h, w, top, on) {
  const at = typeof on === 'function' ? on : groundHeightAt, ga = at(ax, ay, terrain), gb = at(bx, by, terrain);
  const dx = bx - ax, dz = -(by - ay), run = Math.hypot(dx, dz) || 1e-6;
  const geo = new THREE.BoxGeometry(Math.hypot(run, gb - ga), h, w);
  if (top) {
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++)
      if (pos.getY(i) > 0) pos.setZ(i, pos.getZ(i) * top);
    geo.computeVertexNormals();
  }
  geo.translate(0, h / 2 + up, 0);
  geo.applyMatrix4(new THREE.Matrix4().makeRotationZ(Math.atan2(gb - ga, run)));
  geo.applyMatrix4(new THREE.Matrix4().makeRotationY(Math.atan2(-dz, dx)));
  geo.translate((ax + bx) / 2, (ga + gb) / 2, -(ay + by) / 2);
  return geo;
}

// The stops along a line, no further apart than `step`: every corner is one.
function _stops(points, step) {
  const out = [points[0]];
  for (let i = 0; i + 1 < points.length; i++) {
    const [ax, ay] = points[i], [bx, by] = points[i + 1];
    const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / step));
    for (let k = 1; k <= n; k++)
      out.push([ax + (bx - ax) * k / n, ay + (by - ay) * k / n]);
  }
  return out;
}

const _LINE_SOLID = { wall: 0x9a958c, frame: 0x8a6a4c };     // V3.72: slabs
function buildLines(group, lines, terrain, month) {
  const fence = [], green = {}, slabs = { wall: [], frame: [] };
  // Of boards and of stone where they can be (V4.82, 02i-uprights.js), else plain; and only where there are any (V4.86).
  const real = typeof uprightMat === 'function', snow = seasonSnow(month);
  const any = (kind) => real && (lines || []).some((ln) => ln.kind === kind && !_FENCE_KIND[ln.fence_kind] && (ln.points || []).length > 1);
  const wood = any('fence') ? uprightMat('boards', 'boards', UP_WOOD.rail, snow) : null;
  // A wall built of blocks, each its own stone, where that can be (V5.12, 02t-laid.js), and flat ones on top of it: all of a yard's walls, or none.
  const walls = !any('wall') ? [] : lines.filter((ln) => ln.kind === 'wall' && (ln.points || []).length > 1).map((ln) => [ln.points, ln.height_m || 1.2, ln.width_m || 0.2]);
  const blocks = walls.length && typeof wallLaid === 'function' && wallLaid(walls.map(([p, h, w]) => [p, h - COPING_M, w]), terrain);
  if (blocks) thingsJoined(group, blocks)[0].name = 'walls';
  const made = { wall: walls.length && !blocks ? uprightMat('stones', 'stones', null, snow) : null, frame: any('frame') ? uprightMat('boards', 'boards', UP_WOOD.frame, snow) : null };
  const topped = (blocks || made.wall) && typeof copingLaid === 'function' && copingLaid(group, walls, terrain);
  for (const ln of lines || []) {
    const pts = ln.points || [];
    if (pts.length < 2 || (blocks && ln.kind === 'wall')) continue;
    const h = ln.height_m || 1.2;
    if (ln.kind === 'strip') continue;        // on the ground: buildSite
    if (_LINE_SOLID[ln.kind]) {
      // A wall, and a raised bed's frame (V3.72): slabs along the line.
      if (made[ln.kind] && ln.kind === 'wall') slabs.wall.push(uprightWall(pts, terrain, topped ? h - COPING_M : h, ln.width_m || 0.2));
      else if (made[ln.kind]) slabs[ln.kind].push(...uprightRun(pts, terrain, h, ln.width_m || 0.2));
      else for (let i = 0; i + 1 < pts.length; i++)
        slabs[ln.kind].push(_boxBetween(
          pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], terrain, 0, h,
          ln.width_m || 0.2));
      continue;
    }
    if (ln.kind === 'fence' && buildFenceKind(group, ln, terrain, month)) continue;
    if (ln.kind === 'fence') {
      // Posts and three rails: a fence a person can see through and over.
      const posts = _stops(pts, 2.4);
      const box = wood ? uprightBox : _boxBetween;
      posts.forEach(([x, y], i) => fence.push(box(x - 0.05, y, x + 0.05, y, terrain, 0, h + 0.08, 0.1, !!wood, i * 0.33)));
      // The rails are nailed to one face of the posts, end to end on them, with the post's shade behind and a line between
      // two (V5.12: let into the middle of each, they grew out of it). At a bend one runs on to where it meets the next.
      const thick = 0.026, off = 0.05 + thick / 2, way = posts.slice(1).map((q, i) => { const dx = q[0] - posts[i][0], dy = q[1] - posts[i][1], l = Math.hypot(dx, dy) || 1e-6; return [dx / l, dy / l]; });
      const bend = (i) => { const a = way[i - 1], b = way[i]; if (!a || !b) return a || b ? 0.05 : 0; const t = Math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]); return Math.max(-0.12, Math.min(0.12, off * Math.tan(Math.max(-2.4, Math.min(2.4, t)) / 2))) - 0.0015; };
      way.forEach(([ux, uy], i) => {
        const a = bend(i), b = bend(i + 1), nx = uy * off, ny = -ux * off, p = posts[i], q = posts[i + 1];
        [0.2, 0.5, 0.8].forEach((up, k) => fence.push(box(p[0] + nx - ux * a, p[1] + ny - uy * a, q[0] + nx + ux * b, q[1] + ny + uy * b,      // the top rail under the posts' tops
          terrain, up * h, 0.12 * h, thick, false, wood ? i * 3 + k : 0)));
      });
    } else {
      // An existing hedge (V3.75), at its height and width, in its kind's
      // green (HEDGE_LOOK, 02d-kinds.js).
      const key = HEDGE_LOOK[ln.hedge_kind] ? ln.hedge_kind : 'other';
      (green[key] = green[key] || []).push([pts, h, ln.width_m || 1.5]);
    }
  }
  const add = (geos, colour, name, mat) => {
    if (!geos.length) return;
    const mesh = new THREE.Mesh(geos.length === 1 ? geos[0] : mergeGeometries(geos, false),
      mat || new THREE.MeshStandardMaterial({ color: colour, roughness: 1 }));
    mesh.name = name;
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
  };
  add(fence, 0xb9a98c, 'fences', wood);
  add(slabs.wall, _LINE_SOLID.wall, 'walls', made.wall);
  add(slabs.frame, _LINE_SOLID.frame, 'frames', made.frame);
  // Of leaves, or bare and twiggy with them down (V4.82); one plain mass at its
  // height and width where that cannot be drawn.
  for (const key in green) if (!(typeof buildHedge === 'function' && buildHedge(group, key, green[key], terrain, month)))
    add(green[key].flatMap(([pts, h, w]) => { const s = _stops(pts, 2); return s.slice(1).map((q, i) => _boxBetween(s[i][0], s[i][1], q[0], q[1], terrain, 0, h, w, 0.6)); }),
        hedgeColour(key, month), 'hedges:' + key);
}

// ── one drawing for all of a kind ──────────────────────────────────────────

// The example park has fifty-three beds and forty-seven lengths of gravel, and
// the graphics card was told of each in every frame (V4.92, F400). Those of one
// material are one mesh, each painted where the first of them was. So one may only
// go forward past what it does not touch: what is painted between them lies
// over the one and under the other. `userData.areas` says what a joined one was,
// for a probe.
function surfacesJoined(group) {
  const kind = (o) => [o.material.uuid, !!o.geometry.index].concat(Object.keys(o.geometry.attributes).sort()).join();
  const apart = (a, b) => a.max.x < b.min.x || b.max.x < a.min.x || a.max.z < b.min.z || b.max.z < a.min.z;
  const painted = [];                    // in order: {kind, all: [mesh], boxes: [Box3]}
  for (const o of group.children.filter((c) => c.isMesh && c.visible && c.renderOrder < 0).sort((a, b) => a.renderOrder - b.renderOrder)) {
    const flat = /^(surface:|street:|strip$)/.test(o.name) && !Array.isArray(o.material) && !o.material.transparent && o.name !== 'surface:water';
    const box = new THREE.Box3().setFromBufferAttribute(o.geometry.attributes.position), mine = flat && kind(o);
    let at = painted.length - 1;
    while (flat && at >= 0 && painted[at].kind !== mine && painted[at].boxes.every((b) => apart(b, box))) at--;
    if (flat && at >= 0 && painted[at].kind === mine) { painted[at].all.push(o); painted[at].boxes.push(box); }
    else painted.push({ kind: mine, all: [o], boxes: [box] });
  }
  for (const { all: [first, ...rest] } of painted) {
    const all = [first].concat(rest), geo = rest.length ? mergeGeometries(all.map((o) => o.geometry), false) : null;
    if (!geo) continue;
    let from = 0;
    first.userData.areas = all.map((o) => { const at = from; from += o.geometry.attributes.position.count; return { name: o.name, order: o.renderOrder, from: at }; });
    for (const o of all) o.geometry.dispose();
    for (const o of rest) group.remove(o);
    first.geometry = geo;
  }
}

// ── everything on the ground ────────────────────────────────────────────────

function buildSite(group, sc) { atOnce(siteSteps(group, sc)); }       // 04-quality.js
function* siteSteps(group, sc) {
  const t = sc.terrain || null, m = sc.month;
  setSiteRises(sc.surfaces, sc);     // a raised bed's soil (V3.73, 02d-kinds.js), and a floor
  setSeedbed(sc);                    // where what spreads may come up (V5.25, there too)
  if (typeof groundShade === 'function' && QUALITY > 0) yield* groundShadeSteps(sc);       // V4.81
  yield;
  if (typeof buildWater === 'function') buildWater(sc);                        // V4.83
  if (sc.street) yield* streetSteps(group, sc);                // 02u-street.js (V5.13)
  for (const s of sc.surfaces || []) {
    const flags = typeof flagsLie === 'function' && flagsLie(s, m), kind = flags ? 'flag_bed' : layAs(s, m);       // whole stones, on grit (V5.12, 02t-laid.js)
    if (buried(sc, s)) continue;                                  // a wild landscape's floors and its water (V5.14)
    let mat = siteMat(kind, m, s.lift_m > 0);
    if (kind === 'custom' && !_winter(m)) {
      // The person's own colour, flat: one material for this one surface.
      mat = new THREE.MeshStandardMaterial(Object.assign({ color: s.color || '#9e9e9e',
        roughness: 1, side: s.lift_m > 0 ? THREE.DoubleSide : THREE.FrontSide }, s.lift_m > 0 ? {} : _sitePulled()));
      mat.userData.look = 'custom';
    }
    // The yard's own lawn runs on level over what was heaped and dug in it. What reaches from one bed to the next
    // (src/scene_seams.py) lies on the ground as they do: on the level between two heaps, the grass of outside the yard
    // stood through it, a pale patch with a hard edge (V5.32, F564).
    const lawn = s.base && s.kind === 'lawn';
    const mesh = _surfaceMesh(group, s.ring, kind, mat, t, 'surface:' + (s.driven ? kind : s.kind), s.lift_m, s.edge === 'boards' && typeof liesOn === 'function' ? liesOn(s) : lawn);
    if (s.level && mesh) mesh.castShadow = true;                  // it stands clear of the ground (V5.42, 02ya-deck.js)
    if (lawn && mesh) group.userData.lawn = mesh.renderOrder;                       // (a swale in it is painted next, 02n-lie.js)
    if (flags) flagsLaid(group, s, t); else if (typeof boardsLie === 'function' && boardsLie(s, m)) boardsLaid(group, s, t); else if (kind === 'pavers' && typeof courseLaid === 'function') courseLaid(group, s, t, m);
    yield;
  }
  let lies = null;
  for (const ln of sc.lines || [])        // a swale: a ditch in the lawn (V5.12, 02n-lie.js), or a strip at its width
    if (ln.kind === 'strip' && SURFACE_LOOK[ln.look]) {
      if (typeof buildSwale === 'function' && QUALITY > 0 && buildSwale(group, ln, t, m, sc)) (group.userData.dug = group.userData.dug || new Set()).add(ln);
      else for (const ring of _ribbonRings(ln.points || [], ln.width_m || 1.5)) {       // (mown where the lawn is: a bed goes down it as it is)
        lies = lies || _gdLies(sc); if (/lawn$/.test(_gdTopAt(lies, (ring[0][0] + ring[2][0]) / 2, (ring[0][1] + ring[2][1]) / 2) || 'lawn')) _surfaceMesh(group, ring, ln.look, siteMat(ln.look, m), t, 'strip');
      }
    }
  yield;
  buildLines(group, sc.lines, t, m);
  yield;
  yield* kindExtrasSteps(group, sc);        // shores, floors, rocks (V3.73)
  if (typeof buildFringe === 'function') buildFringe(group, sc);     // V4.81
  yield;
  if (typeof buildLitter === 'function') buildLitter(group, sc);     // V4.83
  yield;
  if (typeof buildSnow === 'function') yield* snowSteps(group, sc);  // V4.83
  yield;
  surfacesJoined(group);
}

// ── the outline ─────────────────────────────────────────────────────────────

// Draped over the ground (V3.04): each edge cut into steps of a metre, each
// 12 cm above the ground under it. A ring at a flat 12 cm ran under a slope.
function buildBoundary(group, ring, terrain) {
  if (!ring || ring.length < 3) return;
  const pts = [], closed = ring.concat([ring[0]]);
  for (let i = 0; i + 1 < closed.length; i++) {
    const [x0, y0] = closed[i], [x1, y1] = closed[i + 1];
    const n = terrain ? Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0))) : 1;
    for (let k = 0; k < n; k++) {
      const x = x0 + (x1 - x0) * k / n, y = y0 + (y1 - y0) * k / n;
      pts.push(new THREE.Vector3(x, groundHeightAt(x, y, terrain) + 0.12 + (typeof snowTopAt === 'function' ? snowTopAt(x, y) : 0), -y));
    }
  }
  pts.push(pts[0].clone());
  const line = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(pts),
    new THREE.LineBasicMaterial({ color: 0xf9a825 }));
  line.name = 'boundary';
  group.add(line);
}

// ── buildings / footprints ─────────────────────────────────────────────────

// Massing (the owner's D3): light walls and a darker roof with an overhang,
// and nothing nobody recorded: no colour. Since V4.15 (F330, YD4 reopening D3)
// windows by rule (src/scene_house.py: where a house of this size would have
// them, never where a real one does) and an eavestrough along every gable's
// eaves, whose lines a downspout climbs to (_EAVES, read by 02d-kinds.js). The
// roof is the scene's hint (src/scene_site.py:roof_for): a gable on a clean
// four-corner footprint, its ridge AT the recorded height with the walls
// stopping lower, so a house is never taller than the shade map's; over a house
// of several parts its faces (V5.13, _roofLaid); flat on anything else, and on
// a scene that carries no hint. Since V4.17 (F331) the
// hint follows the City's LiDAR where a scan measured the roof (flat, a gable
// whichever way its ridge ran, or a hip), and your own house is painted by
// rule while the neighbours' go quiet (below, _lookOf).
//
// Static footprints: each ring is extruded and all of a kind merged into one
// mesh, so N buildings cost a few draw calls. The −90° turn is baked into each
// geometry: shape (x, y) → (x, −z), depth → +y. On a slope (V3.04) each stands
// on the lowest ground under its ring, so no side hangs in the air, and keeps
// its height above the highest, so none is buried.
const _ROOF_OVERHANG_M = 0.4, _FLAT_ROOF_M = 0.2;

function _extruded(ring, base, depth) {
  const geo = new THREE.ExtrudeGeometry(
    new THREE.Shape(ring.map(p => new THREE.Vector2(p[0], p[1]))),
    { depth: Math.max(0.05, depth), bevelEnabled: false });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, base, 0);
  return geo;
}

// The walls round a ring, under a roof of slopes: without the lid and the floor they are extruded with. The lid's rim
// comes to the wall's own face, and stood in it under every gable as a line of dots (until V5.36).
function _walled(ring, base, depth) {
  const geo = _extruded(ring, base, depth), side = geo.groups.find((g) => g.materialIndex === 1);
  for (const name of ['position', 'normal', 'uv']) {
    const a = geo.attributes[name], n = a.itemSize;
    geo.setAttribute(name, new THREE.BufferAttribute(a.array.slice(side.start * n, (side.start + side.count) * n), n));
  }
  geo.clearGroups();
  return geo;
}

// Triangles from points given as [x, y(up), z], two-sided at the material.
function _faces(tris) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(tris.flat(2)), 3));
  geo.computeVertexNormals();
  return geo;
}

function _gable(ring, roof, wallTop, ridgeY, walls, roofs, gutters) {
  const [[r0x, r0y], [r1x, r1y]] = roof.ridge;
  const len = Math.hypot(r1x - r0x, r1y - r0y) || 1;
  const ux = (r1x - r0x) / len, uy = (r1y - r0y) / len, vx = -uy, vy = ux;
  // Half the short side: how far the corners stand off the ridge line.
  const half = ring.reduce((s, [x, y]) =>
    s + Math.abs((x - r0x) * vx + (y - r0y) * vy), 0) / ring.length;
  const o = roof.over_m || _ROOF_OVERHANG_M, P = (x, y, h) => [x, h, -y];
  // The two gable ends, in the walls' own colour: each short side, up to the
  // ridge end that sits over its middle.
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i], b = ring[(i + 1) % ring.length];
    const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
    for (const [ex, ey] of roof.ridge)
      if (Math.hypot(mx - ex, my - ey) < 0.05)
        walls.push(_faces([[P(a[0], a[1], wallTop), P(b[0], b[1], wallTop),
                            P(ex, ey, ridgeY)]]));
  }
  // The two slopes, running past the walls by the overhang on every side.
  const eave = ridgeY - (ridgeY - wallTop) * (half + o) / half;
  const ax = r0x - ux * o, ay = r0y - uy * o, bx = r1x + ux * o, by = r1y + uy * o;
  for (const side of [1, -1]) {
    const ox = vx * side * (half + o), oy = vy * side * (half + o);
    const A = P(ax, ay, ridgeY), B = P(bx, by, ridgeY);
    const A2 = P(ax + ox, ay + oy, eave), B2 = P(bx + ox, by + oy, eave);
    roofs.push(_faces([[A, B, B2], [A, B2, A2]]));
    // The eavestrough under this eave, and its line for the downspouts.
    const gx = vx * side * (half + o + _DRIP), gy = vy * side * (half + o + _DRIP);
    if (gutters) gutters.push(_trough(ax + gx, ay + gy, bx + gx, by + gy, eave - _TROUGH / 2));
    _EAVES.push({ ax: ax + gx, ay: ay + gy, bx: bx + gx, by: by + gy, h: eave - _TROUGH / 2,
                  wx: vx * side * half, wy: vy * side * half });
  }
}

// A roof over a house of several parts (V5.13, F465): its faces as src/scene_roofs.py worked them out, [x, y, height over
// the walls' top] at each corner, every one a flat polygon drawn from its middle, so that two that meet share whole edges;
// the walls up its gables; and an eavestrough along each of its eaves.
function _roofLaid(roof, wallTop, walls, roofs, gutters) {
  const at = ([x, y, h]) => [x, wallTop + h, -y], tris = [];
  for (const f of roof.faces) {
    const m = at([0, 1, 2].map((k) => f.reduce((s, p) => s + p[k], 0) / f.length));
    f.forEach((p, i) => tris.push([m, at(p), at(f[(i + 1) % f.length])]));
  }
  roofs.push(_faces(tris));
  // (A low part's may have four corners: it is a wall up to where its slopes are. Never hollow.)
  for (const end of roof.ends || []) walls.push(_faces(end.slice(2).map((p, i) => [at(end[0]), at(end[i + 1]), at(p)])));
  const h = wallTop + roof.eave_m - _TROUGH / 2;
  for (const [ax, ay, bx, by, nx, ny] of roof.eaves || []) {
    const e = { ax: ax + nx * _DRIP, ay: ay + ny * _DRIP, bx: bx + nx * _DRIP, by: by + ny * _DRIP, h, wx: nx, wy: ny };
    if (gutters) gutters.push(_trough(e.ax, e.ay, e.bx, e.by, h));
    _EAVES.push(e);
  }
}
// How high such a roof is over its walls' top at (x, y), or null off it: scene_roofs.height_at.
function roofFacesAt(faces, x, y) {
  let best = null;
  for (const f of faces) {
    const [mx, my, mh] = [0, 1, 2].map((k) => f.reduce((s, p) => s + p[k], 0) / f.length);
    f.forEach((a, i) => {
      const b = f[(i + 1) % f.length], det = (a[0] - mx) * (b[1] - my) - (b[0] - mx) * (a[1] - my);
      if (Math.abs(det) < 1e-12) return;
      const s = ((x - mx) * (b[1] - my) - (b[0] - mx) * (y - my)) / det, t = ((a[0] - mx) * (y - my) - (x - mx) * (a[1] - my)) / det;
      if (s < -1e-9 || t < -1e-9 || s + t > 1 + 1e-9) return;
      const h = mh + s * (a[2] - mh) + t * (b[2] - mh);
      if (best === null || h > best) best = h;
    });
  }
  return best;
}

// ── eavestroughs and windows (V4.15, F330) ─────────────────────────────────
// Every gable's eave line this push, [{ax, ay, bx, by, h, wx, wy}] in plan
// metres, h the trough's height (absolute) and (wx, wy) from the ridge to the
// wall below: a downspout on that wall climbs to it.
let _EAVES = [];
// The trough's middle stands `_DRIP` out from the roof's edge and its rim is as
// high, so the roof runs 3 cm over it, as shingles do. Beside and below the edge
// (to V4.81) it left a slit the sun came through: pale teeth in the eaves' shadow.
const _TROUGH = 0.12, _DRIP = 0.03, _GLASS = 0x56697a, _TRIM = 0xf1ede4;

// A box from (ax, ay) to (bx, by) at height h: the eavestrough.
function _trough(ax, ay, bx, by, h) {
  const len = Math.hypot(bx - ax, by - ay) || 0.01;
  const geo = new THREE.BoxGeometry(len, _TROUGH, _TROUGH);
  geo.rotateY(Math.atan2(by - ay, bx - ax));        // local x along it
  geo.translate((ax + bx) / 2, h, -(ay + by) / 2);
  return geo;
}

// One window: its trim and its glass, [x, y, nx, ny, width, sill, head] from
// src/scene_house.py, its sill and head above the building's floor `lo`: the
// highest ground it stands on, or on a slope they were in its foundation (V5.12).
function _window(w, lo, trims, panes) {
  const [x, y, nx, ny, width, sill, head] = w;
  const h = head - sill, turn = Math.atan2(nx, -ny);      // local +z, out
  const at = (geo, out) => {
    geo.rotateY(turn);
    geo.translate(x + nx * out, lo + sill + h / 2, -(y + ny * out));
    return geo;
  };
  trims.push(at(new THREE.BoxGeometry(width + 0.16, h + 0.16, 0.05), 0.02));
  panes.push(at(new THREE.BoxGeometry(width, h, 0.04), 0.035));
  // A muntin down the middle of a house's window: two lights, not a hole.
  if (width >= 1) trims.push(at(new THREE.BoxGeometry(0.05, h, 0.05), 0.045));
}

// ── whose house, and its paint (V4.17, F331) ───────────────────────────────
// Three looks, none of them chosen by anyone (the owner, V4.16: "I need less
// options not more"). A building the scene marks `own` (its middle inside the
// outline, src/scene_house.py) wears its `paint`: lap siding painted here in
// code, the trim's colour on its corners and windows, its roof's colour. A
// neighbour's (`own: false`) is quieter: pale, its glass near the wall's own
// tone, so a house is there and the eye goes past it. With no outline nobody's
// house is known and every building is the plain massing of before (D3).
const _QUIET = { siding: 0xdcd9d2, roof: 0xb4b0aa, trim: 0xe2dfd9, glass: 0xa3aab0 };
const _PLAIN = { siding: 0xd8d1c3, roof: 0x80766c, trim: _TRIM, glass: _GLASS };
const _COURSE_M = 0.18, _CORNER_M = 0.12;

// Lap siding, one texture for every house, white so the paint tints it: five
// courses a repeat, a shadow under each board's lip. The walls' UVs are in
// metres (ExtrudeGeometry's), so a course is the same height on every wall.
let _sidingTex = null;
function _siding() {
  if (_sidingTex) return _sidingTex;
  const cv = document.createElement('canvas');
  cv.width = 32; cv.height = 160;
  const g = cv.getContext('2d'), course = cv.height / 5;
  for (let i = 0; i < 5; i++) {
    const y0 = i * course;
    const grd = g.createLinearGradient(0, y0, 0, y0 + course);
    grd.addColorStop(0, '#e4e4e4'); grd.addColorStop(0.85, '#ffffff');
    grd.addColorStop(0.86, '#9a9a9a'); grd.addColorStop(1, '#cdcdcd');
    g.fillStyle = grd; g.fillRect(0, y0, cv.width, course);
  }
  _sidingTex = new THREE.CanvasTexture(cv);
  _sidingTex.wrapS = _sidingTex.wrapT = THREE.RepeatWrapping;
  _sidingTex.repeat.set(0.5, 1 / (5 * _COURSE_M));
  if ('colorSpace' in _sidingTex) _sidingTex.colorSpace = THREE.SRGBColorSpace;
  return _sidingTex;
}

// The look a building is drawn in, and the key its meshes merge under.
function _lookOf(bld) {
  if (bld.own && bld.paint) {
    const p = bld.paint, c = (h) => new THREE.Color(h).getHex();
    return { key: 'own:' + p.siding + p.roof + p.trim, siding: c(p.siding),
             roof: c(p.roof), trim: c(p.trim), glass: _GLASS, lap: true, corners: true };
  }
  if (bld.own === false) return Object.assign({ key: 'quiet' }, _QUIET);
  return Object.assign({ key: 'plain' }, _PLAIN);
}

// A hip roof (V4.17: the City's LiDAR saw one): the ridge between the two
// gable-end middles, drawn in by `hip_m` at each end, four slopes past the
// walls by the overhang, an eavestrough round all four.
function _hip(ring, roof, wallTop, ridgeY, roofs, gutters) {
  const [[r0x, r0y], [r1x, r1y]] = roof.ridge;
  const len = Math.hypot(r1x - r0x, r1y - r0y) || 1;
  const ux = (r1x - r0x) / len, uy = (r1y - r0y) / len, vx = -uy, vy = ux;
  const half = ring.reduce((s, [x, y]) =>
    s + Math.abs((x - r0x) * vx + (y - r0y) * vy), 0) / ring.length;
  const o = roof.over_m || _ROOF_OVERHANG_M, P = (x, y, h) => [x, h, -y];
  const cx = (r0x + r1x) / 2, cy = (r0y + r1y) / 2, L = len / 2;
  const hip = Math.min(roof.hip_m || half, L);
  const R0 = P(cx - ux * (L - hip), cy - uy * (L - hip), ridgeY);
  const R1 = P(cx + ux * (L - hip), cy + uy * (L - hip), ridgeY);
  const eave = ridgeY - (ridgeY - wallTop) * (half + o) / half;
  const E = (a, b) => [cx + ux * a * (L + o) + vx * b * (half + o),
                       cy + uy * a * (L + o) + vy * b * (half + o)];
  const at = ([x, y]) => P(x, y, eave);
  const [A, B, C, D] = [E(-1, 1), E(1, 1), E(1, -1), E(-1, -1)];
  roofs.push(_faces([[R0, R1, at(B)], [R0, at(B), at(A)],      // +v side
                     [R1, R0, at(D)], [R1, at(D), at(C)],      // −v side
                     [R0, at(A), at(D)], [R1, at(C), at(B)]]));// the hips
  for (const [p, q] of [[A, B], [B, C], [C, D], [D, A]]) {
    const mx = (p[0] + q[0]) / 2 - cx, my = (p[1] + q[1]) / 2 - cy;
    const k = _DRIP / (Math.hypot(mx, my) || 1);
    const [ax, ay, bx, by] = [p[0] + mx * k, p[1] + my * k, q[0] + mx * k, q[1] + my * k];
    if (gutters) gutters.push(_trough(ax, ay, bx, by, eave - _TROUGH / 2));
    _EAVES.push({ ax, ay, bx, by, h: eave - _TROUGH / 2, wx: mx, wy: my });
  }
}

// The level a building stands on: the highest ground round all of it.
function houseLevel(bld, terrain) {
  const all = bld.outline && bld.outline.length > 2 ? bld.outline : bld.ring;
  return Math.max(...all.map(([x, y]) => groundHeightAt(x, y, terrain)));
}
// From how high the board on corner `i` of a house `h` of buildBuildings starts, or null where there is none (V5.36).
function houseCorner(h, i, foot) {
  const from = h.corners ? h.corners[i] : 0;
  return from === null || h.hi + from > h.wallTop - 0.3 ? null : from > 0 ? h.hi + from : foot;
}
// Corner boards: a trim-coloured post at every corner of the walls.
function _corners(h, trims) {
  const wallTop = h.wallTop - 0.05;                 // the roof comes down over it (its head stood out through one until V5.12)
  h.ring.forEach(([x, y], i) => {
    const lo = houseCorner(h, i, h.lo); if (lo === null) return;
    const geo = new THREE.BoxGeometry(_CORNER_M, wallTop - lo, _CORNER_M);
    geo.translate(x, (lo + wallTop) / 2, -y);
    trims.push(geo);
  });
}

// Give hand-made faces metre UVs like the extrusions': along their own base
// line, and up from the building's base, so the siding's courses run on.
function _lapUV(geo, lo) {
  const pos = geo.attributes.position, uv = new Float32Array(pos.count * 2);
  for (let i = 0; i < pos.count; i += 3) {
    const ax = pos.getX(i), az = pos.getZ(i), bx = pos.getX(i + 1), bz = pos.getZ(i + 1);
    const l = Math.hypot(bx - ax, bz - az) || 1;
    for (let k = 0; k < 3; k++) {
      uv[(i + k) * 2] = ((pos.getX(i + k) - ax) * (bx - ax) + (pos.getZ(i + k) - az) * (bz - az)) / l;
      uv[(i + k) * 2 + 1] = 1 - (pos.getY(i + k) - lo);   // as ExtrudeGeometry's: 1 − depth
    }
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return geo;
}

function buildBuildings(group, buildings, terrain, month) {
  const canopies = [], looks = {};
  _EAVES = [];
  const bucket = (look) => looks[look.key] || (looks[look.key] = {
    look, walls: [], roofs: [], gutters: [], trims: [], panes: [], houses: [], eaves: [] });
  for (const bld of buildings || []) {
    const ring = bld.ring || [];
    if (ring.length < 3) continue;
    // All the parts of a house stand on the one level (V5.36: its `outline`, src/scene_parts.py).
    const hs = ring.map(p => groundHeightAt(p[0], p[1], terrain));
    const lo = Math.min(...hs), hi = houseLevel(bld, terrain);
    const height = Math.max(0.3, bld.height_m || 3), top = hi + height;
    if (bld.kind === 'canopy') { canopies.push(_extruded(ring, lo, top - lo)); continue; }
    const look = _lookOf(bld), b = bucket(look), open = bld.part === 'porch';      // a porch has posts, and no walls
    const walls = [], roof = bld.roof || {}, eaves = _EAVES.length;
    let wallTop = top;
    if ((roof.form === 'gable' || roof.form === 'hip') && roof.ridge && roof.rise_m > 0) {
      wallTop = top - roof.rise_m;
      if (!open) walls.push(_walled(ring, lo, wallTop - lo));
      if (roof.form === 'hip') _hip(ring, roof, wallTop, top, b.roofs, b.gutters);
      else _gable(ring, roof, wallTop, top, walls, b.roofs, b.gutters);
    } else if (roof.faces && roof.faces.length) {
      wallTop = top - roof.rise_m;
      if (!open) walls.push(_walled(ring, lo, wallTop - lo));
      _roofLaid(roof, wallTop, walls, b.roofs, b.gutters);
    } else if (roof.form === 'flat' && height > 1) {
      // A slab a little wider than the walls, about the footprint's middle.
      const xs = ring.map(p => p[0]), ys = ring.map(p => p[1]);
      const cx = (Math.min(...xs) + Math.max(...xs)) / 2, w = Math.max(...xs) - Math.min(...xs);
      const cy = (Math.min(...ys) + Math.max(...ys)) / 2, d = Math.max(...ys) - Math.min(...ys);
      const kx = (w + 2 * _ROOF_OVERHANG_M) / Math.max(w, 0.1);
      const ky = (d + 2 * _ROOF_OVERHANG_M) / Math.max(d, 0.1);
      wallTop = top - _FLAT_ROOF_M;
      if (!open) walls.push(_extruded(ring, lo, wallTop - lo));
      b.roofs.push(_extruded(ring.map(([x, y]) => [cx + (x - cx) * kx, cy + (y - cy) * ky]),
                             top - _FLAT_ROOF_M, _FLAT_ROOF_M));
    } else {
      walls.push(_extruded(ring, lo, top - lo));      // no hint: a box, as before
    }
    // The extrusions' UVs are metres; the gable ends get the same.
    for (const w of walls) b.walls.push(look.lap ? (w.attributes.uv ? w : _lapUV(w, lo)) : w);
    const windows = typeof deckWindows === 'function' ? deckWindows(bld, hi, wallTop, terrain) : bld.windows;      // (behind a deck they are up with its floor, V5.42)
    const h = { ring, lo, hi, wallTop, walls, windows, corners: bld.corners, open, bld,
                small: !bld.outline && top - hi < 3.4, pitched: wallTop < top - _FLAT_ROOF_M - 0.01 };
    if (look.corners && !open) _corners(h, b.trims);
    b.houses.push(h); b.eaves.push(..._EAVES.slice(eaves));
    for (const w of windows || []) _window(w, hi, b.trims, b.panes);
    if (typeof doorsPlain === 'function') doorsPlain(h, look, terrain, b);      // V5.36, 02qa-doors.js
  }
  const add = (geos, mat, name, keepUV) => {
    if (!geos.length) return;
    // The extrusions carry an index and UVs and the hand-made faces neither.
    const plain = geos.map((g) => {
      const n = g.index ? g.toNonIndexed() : g;
      if (!keepUV) n.deleteAttribute('uv');
      if (n !== g) g.dispose();
      return n;
    });
    const mesh = new THREE.Mesh(plain.length === 1 ? plain[0] : mergeGeometries(plain, false), mat);
    mesh.name = name;
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
  };
  const snow = _winter(month);
  if (snow && typeof snowOnRoofs === 'function') snowOnRoofs(group, Object.values(looks).flatMap((b) => b.roofs));      // V4.83
  for (const { look, walls, roofs, gutters, trims, panes, houses, eaves } of Object.values(looks)) {
    if (typeof houseDressed === 'function' && houseDressed(group, look, { roofs, houses, eaves }, snow)) continue;      // V5.12, 02q-house.js
    // Yours and an unknown's keep the names they had ('buildings', 'roofs', …;
    // the two never share a scene: an unknown is one with no outline), a
    // neighbour's are marked quiet.
    const q = look.key === 'quiet' ? '-quiet' : '';
    const nm = (base) => base + q;
    add(walls, new THREE.MeshStandardMaterial({ color: look.siding, roughness: 0.95,
      map: look.lap ? _siding() : null, side: THREE.DoubleSide,
      shadowSide: THREE.BackSide }), nm('buildings'), look.lap);      // its far side casts: a wall the sun grazed was striped by its own shadow (V4.81)
    add(roofs, new THREE.MeshStandardMaterial({      // snow lies on a roof too
      color: snow ? 0xe6ebf1 : look.roof, roughness: 0.9,
      side: THREE.DoubleSide }), nm('roofs'));
    add(gutters, new THREE.MeshStandardMaterial({ color: look.trim, roughness: 0.6 }),
        nm('eavestroughs'));
    add(trims, new THREE.MeshStandardMaterial({ color: look.trim, roughness: 0.7 }),
        nm('window-trim'));
    add(panes, new THREE.MeshStandardMaterial({ color: look.glass, roughness: 0.2 }),
        nm('windows'));
  }
  add(canopies, new THREE.MeshStandardMaterial({ color: 0x4e6e52, roughness: 1,
    transparent: true, opacity: 0.85 }), 'canopys');
}

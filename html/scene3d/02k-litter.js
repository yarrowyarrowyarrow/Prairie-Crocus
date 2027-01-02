// html/scene3d/02k-litter.js — leaves that have come down (V4.83, F394).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// In October every shrub stood bare over clean soil and there was not a leaf on
// the lawn: the leaves turned in September and were gone. They are the same
// leaves, so this puts them on the ground: round the plant that dropped them, in
// the colour it turned, thick under its crown and thinning past it. A bed keeps
// them, a lawn some, a walk few; in April what a bed kept is still there, brown
// and flat, which is what the bumble bee queens and the moths under it are
// waiting in (P5: leave the leaves).
//
//   buildLitter(group, sc)   one sheet over the yard, laid like grass over an
//                            edge (02h-groundlook.js): paint, no depth, before
//                            anything that stands.
//
// How many have fallen is the scene's to say (`scene.season.fallen` and
// `.kept`, src/scene_season.py). How thick they lie, and how far they blow, is an
// estimate: nobody counts leaves (P9).
//
// The sheet is one square of leaves (GROUND_OF.litter) read twice, turned, and
// one picture of the yard from above: how thickly they lie at each place, and
// of what colour. Every leaf has a chance of its own, and is there where they
// lie thicker than that; its colour is read a step to one side of it, so under
// two crowns lie the leaves of both.

const LITTER = {
  size: 1.1, leaves: 700, px: 1024, deep: 0.022,
  // Of what comes down on it, the share that stays. A walk, a patio, a deck is
  // swept, and they blow off it; a lawn is raked before spring.
  keeps: { bed: 1, mulch: 1, meadow: 0.95, young_meadow: 0.95, rain_garden: 1, rain_floor: 1, seeded: 0.8, lawn: 0.68, gravel: 0.6, stepping_stones: 0.6, water: 0.3, road: 0.2, sidewalk: 0.22 },
  hard: 0.28, raked: 0.1, wild: 0.9,
  // Where the wind drops them: how far from it, and what stays there.
  wall: [0.45, 0.95], fence: [0.5, 1], curb: [0.6, 1],
  old: 0x7b6650,               // a winter on
};
GROUND_OF.litter = { make: 'litter', laid: true, chance: true, size: LITTER.size, px: LITTER.px, deep: LITTER.deep };

// A leaf lying where it fell: curled along itself and across, whichever side up.
// (`col`: its own; else white, for a sheet that colours each: uLtYard.)
function _ltLeaf(P, x, y, z, az, len, half, form, curl, cup, tip, light, col = [1, 1, 1]) {
  const n0 = P.n, t0 = P.t, w = _UP_FORM[form], n = w.length - 1, c = Math.cos(az), s = Math.sin(az); let was = -1;
  for (let k = 0; k <= n; k++) {
    const t = k / n, u = t - 0.5, b = half * w[k], rise = curl * 4 * u * u * len * 0.32 + tip * u * len, slope = curl * 8 * u * 0.32 + tip;
    const put = (e, l) => {
      const px = u * len, py = e * b, h = rise + cup * e * e * b * 0.9, sy = cup * 1.8 * e, nx = -slope, ny = -sy;
      return P.at(x + px * c - py * s, y + px * s + py * c, Math.max(0.0005, z + h), nx * c - ny * s, nx * s + ny * c, 1, col, light * l, t, e);
    };
    const i = put(-1, 0.94); put(-0.02, 1); put(0.02, 1); put(1, 0.96);
    if (was >= 0) for (const j of [0, 1, 2]) { P.tri(was + j, i + j, was + j + 1); P.tri(was + j + 1, i + j, i + j + 1); }
    was = i;
  }
  // Its stalk.
  const q = [x - 0.5 * len * c, y - 0.5 * len * s], i = P.at(q[0] - s * 0.0006, q[1] + c * 0.0006, z + 0.002, -s, c, 0.6, col, light * 0.8, 0, 0); P.at(q[0] + s * 0.0006, q[1] - c * 0.0006, z + 0.002, s, -c, 0.6, col, light * 0.8, 0, 0); P.at(q[0] - c * len * 0.4, q[1] - s * len * 0.4, z + 0.002, 0, 0, 1, col, light * 0.8, 0, 0);
  P.tri(i, i + 1, i + 2);
  P.wrap(n0, t0, x, y, len);
}
Object.assign(GROUND_MAKE, {
  litter: (P, of, rng) => {
    const S = of.size, side = Math.round(Math.sqrt(LITTER.leaves));
    for (let i = 0; i < side * side; i++) {
      const [x, y] = _gdPlace((i * 7919) % (side * side), side, S, rng), kind = rng(), big = 0.7 + 0.6 * rng();
      const [form, len, half] = kind < 0.5 ? ['oval', 0.056, 0.0165] : kind < 0.72 ? ['heart', 0.05, 0.02] : kind < 0.86 ? ['leaflet', 0.05, 0.018] : ['oval', 0.066, 0.009];
      P.grain = [0, 0, 7.01 + 0.98 * rng()];                      // the whole part a leaf, the rest its chance
      _ltLeaf(P, x, y, 0.001 + (i / (side * side)) * of.deep * 0.5, rng() * 6.283, len * big, half * big, form, (rng() - 0.3) * 1.1, (rng() - 0.35) * 1.5, (rng() - 0.5) * 0.35, 0.72 + rng() * 0.36);
    }
  },
});

// ── how thick, where ────────────────────────────────────────────────────────

// Whether any could lie this month: what a glance says, before the yard is looked over.
function litterTime(sc) {
  const say = seasonLitter(sc.month);
  return !seasonSnow(sc.month) && (say.fallen > 0.02 || say.kept > 0.02 || (sc.surfaces || []).some((s) => s.kind === 'leaves' && s.ring && s.ring.length > 2));
}
// The yard from above: the colour of what lies at each place, and in alpha how
// thickly. Null where nothing does.
function litterYard(sc) {
  const say = seasonLitter(sc.month), left = (sc.surfaces || []).filter((s) => s.kind === 'leaves' && s.ring && s.ring.length > 2), b = sc.focus || sc.bounds;
  if (!b || !litterTime(sc)) return null;
  const old = say.kept > say.fallen, share = Math.max(say.kept * 0.62, say.fallen), from = [];
  // This fall they all drop them alike, but for a tree whose record says that it turns later than the rest (V5.46,
  // src/scene_season.py): none while it is green, and then as it turns.
  const dropped = (p) => (old || !p.turns_late || p.season.look === 'bare' ? 1 : p.season.look === 'turning' ? p.season.t : 0);
  if (share > 0.02) for (const p of (sc.plants || []).filter(standing)) {
    const look = p.season && p.season.look;
    if (/tree|shrub|vine/.test(p.plant_type || '') && !/evergreen/.test(p.foliage_type || '') && look && look !== 'held' && (p.canopy_m || 0) > 0.2 && dropped(p)) from.push(p);
  }
  // A hedge drops its own all along it; a cedar keeps them (HEDGE_LEAF, 02i-uprights.js).
  const hedges = share <= 0.02 ? [] : (sc.lines || []).filter((l) => l.kind === 'hedge' && (l.points || []).length > 1).map((l) => [l, (HEDGE_LEAF[l.hedge_kind] || HEDGE_LEAF.other).fall]).filter((h) => h[1]);
  if (!from.length && !hedges.length && !left.length) return null;
  const N = 256, pad = 9, x0 = b.min_x - pad, y0 = b.min_y - pad, w = b.max_x - b.min_x + 2 * pad, h = b.max_y - b.min_y + 2 * pad, sx = N / w, sy = N / h, X = (x) => (x - x0) * sx, Y = (y) => (y - y0) * sy;
  const sheet = () => { const c = document.createElement('canvas'); c.width = c.height = N; return c.getContext('2d', { willReadFrequently: true }); }, hue = sheet(), much = sheet();
  const brown = '#' + LITTER.old.toString(16).padStart(6, '0');
  hue.fillStyle = brown; hue.fillRect(0, 0, N, N); much.fillStyle = '#000'; much.fillRect(0, 0, N, N);
  const said = (c) => { if (old) c.lerp(new THREE.Color(LITTER.old), 0.85); return c.getStyle(THREE.SRGBColorSpace).match(/[\d.]+/g).slice(0, 3).map(Math.round).join(','); };
  const thick = (tall) => share * (0.42 + 0.46 * Math.min(1, tall / 3.5));
  const run = (g, pts, wide) => { g.lineWidth = 2 * wide * Math.max(sx, sy); g.lineCap = g.lineJoin = 'round'; g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(X(x), Y(y)) : g.moveTo(X(x), Y(y)))); g.stroke(); };
  for (const [l, fall] of hedges) {
    const c = new THREE.Color(0, 0, 0); for (const f of fall) c.add(new THREE.Color(f));
    const rgb = said(c.multiplyScalar(1 / fall.length)), tall = l.height_m || 1.5, w = (l.width_m || 0.8) / 2, far = 0.3 + 0.2 * tall;
    // Wide and thin first, then narrower and thicker, each over the last.
    for (const [out, q] of [[1, 0.2], [0.7, 0.3], [0.4, 0.45], [0.12, 0.6]]) for (const [g, tone, at] of [[hue, rgb, 0.8], [much, '255,255,255', thick(tall)]]) { g.strokeStyle = `rgba(${tone},${(at * q).toFixed(3)})`; run(g, l.points, w + out * far); }
  }
  for (const p of from) {
    // A crown drops them under itself, and a tall one farther.
    const tall = p.height_m || 1, r = (p.canopy_m || 1) / 2, R = r * 1.25 + 0.14 * tall + 0.2, k = thick(tall) * dropped(p), px = X(p.x), py = Y(p.y);
    const lay = (g, rgb, at) => { const grd = g.createRadialGradient(px, py, 0, px, py, R * sx); for (const [t, q] of [[0, 1], [0.45, 0.92], [0.72, 0.5], [0.9, 0.14], [1, 0]]) grd.addColorStop(t, `rgba(${rgb},${(at * q).toFixed(3)})`); g.fillStyle = grd; g.setTransform(1, 0, 0, sy / sx, 0, py * (1 - sy / sx)); g.fillRect(px - R * sx, py - R * sx, 2 * R * sx, 2 * R * sx); g.setTransform(1, 0, 0, 1, 0, 0); };
    lay(hue, said(new THREE.Color(p.fall_color || 0xb9914e)), 0.95); lay(much, '255,255,255', Math.min(0.96, k));
  }
  // What is under them keeps them or not.
  const ringOn = (g, ring) => { g.beginPath(); ring.forEach(([x, y], i) => (i ? g.lineTo(X(x), Y(y)) : g.moveTo(X(x), Y(y)))); g.closePath(); g.fill(); };
  const ground = sheet(), open = openGround(sc), wild = open && open !== 'quiet_lawn';      // round it is a lawn too (V4.97), or a wild landscape that nobody rakes (V5.14)
  ground.fillStyle = grey(wild ? LITTER.wild : LITTER.keeps.lawn * (old ? LITTER.raked : 1)); ground.fillRect(0, 0, N, N);
  const keeps = (kind) => { const look = SURFACE_LOOK[kind], q = kind in LITTER.keeps ? LITTER.keeps[kind] : look && look.hard ? LITTER.hard : 0.7; return old && kind === 'lawn' ? q * LITTER.raked : q; };
  function grey(q) { const v = Math.round(255 * q); return `rgb(${v},${v},${v})`; }
  for (const s of (sc.surfaces || []).map((s, i) => [s, (SURFACE_LOOK[s.kind] || SURFACE_LOOK.custom).rank + i * 1e-3]).sort((p, q) => p[1] - q[1]).map((p) => p[0])) if (s.ring && s.ring.length > 2) { ground.fillStyle = grey(keeps(s.kind)); ringOn(ground, s.ring); }
  const lies = streetLies(sc), roads = lies.filter(([kind]) => kind === 'road').map(([, ring]) => ring);        // 02u-street.js
  ground.fillStyle = grey(keeps('sidewalk')); for (const [kind, ring] of lies) if (kind === 'sidewalk') ringOn(ground, ring);
  // They blow until something stops them: a wall, a fence or a hedge, a curb.
  ground.lineJoin = 'round';
  const along = (pts, [far, share], shut) => { ground.strokeStyle = grey(share); ground.lineWidth = 2 * far * Math.max(sx, sy); ground.beginPath(); pts.forEach(([x, y], i) => (i ? ground.lineTo(X(x), Y(y)) : ground.moveTo(X(x), Y(y)))); if (shut) ground.closePath(); ground.stroke(); };
  for (const s of sc.buildings || []) if (s.kind !== 'canopy' && s.ring && s.ring.length > 2) along(s.ring, LITTER.wall, true);
  for (const s of sc.lines || []) if (s.kind !== 'strip' && s.kind !== 'frame' && (s.points || []).length > 1) along(s.points, LITTER.fence);
  // (Along the curb and on the road's side of it: under each kerb the road is what is in hand.)
  ground.fillStyle = grey(keeps('road')); for (const ring of roads) ringOn(ground, ring);
  if (roads.length) {
    ground.save(); ground.beginPath(); for (const ring of roads) { ring.forEach(([x, y], i) => (i ? ground.lineTo(X(x), Y(y)) : ground.moveTo(X(x), Y(y)))); ground.closePath(); } ground.clip();
    for (const ring of streetKerbs(sc)) along(ring, LITTER.curb, true);
    ground.restore();
  }
  much.globalCompositeOperation = 'multiply'; much.drawImage(ground.canvas, 0, 0); much.globalCompositeOperation = 'source-over';
  // A patch of leaves somebody left is a ground of its own (GROUND_OF.drift): here are the few that blew off it, where no more lie.
  much.globalCompositeOperation = 'lighten';
  for (const s of left) for (const [far, q] of [[0.75, 0.13], [0.42, 0.3]]) { much.strokeStyle = grey(q); run(much, s.ring.concat([s.ring[0]]), far); }
  much.globalCompositeOperation = 'source-over';
  const c = hue.getImageData(0, 0, N, N).data, m = much.getImageData(0, 0, N, N).data; let most = 0;
  for (let i = 0; i < c.length; i += 4) { c[i + 3] = m[i]; if (m[i] > most) most = m[i]; }
  return most < 6 ? null : { data: new Uint8Array(c.buffer), N, box: [x0, y0, 1 / w, 1 / h], ring: [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]], old: old ? 0.75 : 0.3 };
}

// ── the sheet ───────────────────────────────────────────────────────────────

const _LT = { uLtYard: { value: null }, uLtBox: { value: new THREE.Vector4() }, uLtOld: { value: 0.3 } };      // (and of the square itself uLtFace, uLtSize: litterMat)
const _LT_PARS = `varying vec3 vLtW;
uniform sampler2D uLtFace, uLtYard, uGdWide, uGdShade; uniform vec4 uLtBox, uLtSize, uGdShadeBox; uniform float uLtOld, uGdNear;      // size: 1 / side, texels a metre, 0, 0
// One laying of leaves: the colour of the one at \`at\`, and whether it is there.
vec4 ltLay( vec2 at, vec2 dx, vec2 dy, vec2 m, float much, float far, out vec2 tilt ) {
  vec4 c = textureGrad( map, at, dx, dy ), f = textureGrad( uLtFace, at, dx, dy );
  float own = f.b, there = c.a * mix( smoothstep( 0.0, 0.03, much - own ), much, far );
  // A leaf blew here from a step or two away: which way is its own, and from far off
  // a drift's.
  vec2 blew = mix( fract( own * vec2( 91.7, 37.3 ) ) - 0.5, ( texture2D( uGdWide, m / 2.3 ).gb - 0.5 ) * 1.6, far );
  vec3 hue = textureLod( uLtYard, ( m + blew * 2.6 - uLtBox.xy ) * uLtBox.zw, 0.0 ).rgb;
  float gone = mix( step( 1.0 - uLtOld, fract( own * 57.1 ) ), uLtOld, far ), tone = mix( 0.66 + 0.68 * fract( own * 23.9 ), 1.0, far );
  tilt = f.xy * 2.0 - 1.0;
  // No two of one brown: a little redder, a little greyer.
  hue *= mix( mix( vec3( 1.22, 0.94, 0.66 ), vec3( 0.88, 0.98, 1.12 ), fract( own * 71.3 ) ), vec3( 1.0 ), far );
  return vec4( c.rgb * mix( hue, vec3( 0.17, 0.115, 0.07 ), gone * 0.8 ) * tone * 1.5, there );
}
`;
const _LT_MAP = `
vec2 ltM = vec2( vLtW.x, - vLtW.z ), ltIn = ( ltM - uLtBox.xy ) * uLtBox.zw;
float ltMuch = texture2D( uLtYard, ltIn ).a; if ( ltMuch < 0.012 || max( abs( ltIn.x - 0.5 ), abs( ltIn.y - 0.5 ) ) > 0.5 ) discard;
// They gather in drifts, and leave places bare; but not where they were left on purpose.
ltMuch *= mix( clamp( 0.45 + 1.1 * texture2D( uGdWide, ltM / 3.7 ).r + 0.5 * ( texture2D( uGdWide, ltM / 1.3 + 0.31 ).b - 0.5 ), 0.0, 1.4 ), 1.0, smoothstep( 0.88, 0.95, ltMuch ) );
vec2 ltA = ltM * uLtSize.x, ltB = vec2( 0.62 * ltM.x - 0.785 * ltM.y, 0.785 * ltM.x + 0.62 * ltM.y ) * uLtSize.x * 1.13 + 0.37;
vec2 ltDx = dFdx( ltM ) * uLtSize.x, ltDy = dFdy( ltM ) * uLtSize.x;
float ltLod = 0.25 * log2( max( dot( ltDx, ltDx ) * dot( ltDy, ltDy ), 1e-20 ) ) + log2( uLtSize.y ), ltFar = smoothstep( 3.3, 5.4, ltLod );
vec2 ltTa, ltTb; vec4 ltTop = ltLay( ltA, ltDx, ltDy, ltM, ltMuch, ltFar, ltTa ), ltLow = ltLay( ltB, ltDx, ltDy, ltM, ltMuch, ltFar, ltTb );
float ltCover = ltTop.a + ltLow.a * ( 1.0 - ltTop.a ), ltDark = 0.0;
#if NUM_DIR_LIGHTS > 0
// Each stands a little off the ground, and has a shadow under it.
if ( ltFar < 0.9 && uGdNear > 0.5 ) {
  vec3 ltL = inverseTransformDirection( directionalLights[ 0 ].direction, viewMatrix ); vec2 ltTo = vec2( ltL.x, - ltL.z ) / max( ltL.y, 0.3 ) * 0.009 * uLtSize.x;
  vec4 c = textureGrad( map, ltA + ltTo, ltDx, ltDy ); float own = textureGrad( uLtFace, ltA + ltTo, ltDx, ltDy ).b; ltDark = c.a * smoothstep( 0.0, 0.03, ltMuch - own ) * ( 1.0 - ltFar );
}
#endif
ltDark *= 0.42; float ltAll = ltCover + ( 1.0 - ltCover ) * ltDark; if ( ltAll < 0.01 ) discard;
vec3 ltHue = ( mix( ltLow.rgb * ( 1.0 - 0.8 * ltDark ), ltTop.rgb, ltTop.a / max( ltCover, 0.001 ) ) ) * ltCover / ltAll;
diffuseColor = vec4( ltHue, ltAll );
vec2 ltTilt = mix( ltTb, ltTa, clamp( ltTop.a / max( ltCover, 0.001 ), 0.0, 1.0 ) ) * ( 1.0 - ltFar );
`;
function litterMat() {
  const key = 'litter' + QUALITY; let mat = SITE_MATS[key];
  if (mat) return mat;
  const made = groundSquare('litter'); if (!made) return null;
  _gdWide();
  const its = { uLtFace: { value: made.face }, uLtSize: { value: new THREE.Vector4(1 / made.size, made.map.image.width / made.size, 0, 0) } };      // (one Detail's is not the other's)
  mat = SITE_MATS[key] = new THREE.MeshLambertMaterial(Object.assign({ map: made.map }, _gdBlend(), _sitePulled()));
  mat.userData.look = 'litter';
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, GROUND_U, _LT, its);
    shader.vertexShader = 'varying vec3 vLtW;\n' + shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvLtW = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
    shader.fragmentShader = shader.fragmentShader.replace('#include <map_pars_fragment>', '#include <map_pars_fragment>\n' + _LT_PARS).replace('#include <map_fragment>', _LT_MAP)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec3 n = inverseTransformDirection( normalize( vNormal ), viewMatrix ); if ( n.y < 0.0 ) n = - n;
  normal = normalize( ( viewMatrix * vec4( normalize( n + 0.8 * vec3( ltTilt.x, 0.0, - ltTilt.y ) ), 0.0 ) ).xyz ); }`)
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= texture2D( uGdShade, ( ltM - uGdShadeBox.xy ) * uGdShadeBox.zw ).r;');
  };
  mat.customProgramCacheKey = () => 'litter' + QUALITY;
  return mat;
}

function buildLitter(group, sc) {
  if (typeof QUALITY === 'undefined' || QUALITY === 0 || typeof groundSquare !== 'function') return null;
  const yard = litterYard(sc), mat = yard && litterMat();
  if (!mat) return null;
  let t = _LT.uLtYard.value;
  if (!t) { t = _LT.uLtYard.value = new THREE.DataTexture(yard.data, yard.N, yard.N, THREE.RGBAFormat); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = t.minFilter = THREE.LinearFilter; }
  t.image = { data: yard.data, width: yard.N, height: yard.N }; t.needsUpdate = true;
  _LT.uLtBox.value.set(...yard.box); _LT.uLtOld.value = yard.old;
  // Over the grass on an edge, and with the ground wherever it goes down or up (V5.12: on level, they were a lid on a rain
  // garden and went under a heaped bed); and once more on each raised bed's soil, over that.
  const lay = (ring, lift, order, s) => {
    const up = lift + _SITE_LIFT_M * 9, t = sc.terrain || null, on = !lift && typeof shapedOver === 'function' ? shapedOver([...ring[0], ...ring[2]]) : null;
    const mesh = new THREE.Mesh(on || (s && s.edge === 'boards' && typeof liesOn === 'function' ? floorOver(ring, liesOn(s), t, up, 1) : drapedShape(ring, t, up, 1)), mat);
    if (on) mesh.position.y = up + 0.02;
    mesh.name = 'litter'; mesh.receiveShadow = true; mesh.renderOrder = SITE_ORDER + order;
    group.add(mesh);
  };
  lay(yard.ring, 0, _SITE_UP - 0.4);
  for (const s of sc.surfaces || []) if (s.lift_m > 0 && s.ring && s.ring.length > 2) lay(s.ring, s.lift_m, _SITE_UP + 0.4, s);
  return yard;
}

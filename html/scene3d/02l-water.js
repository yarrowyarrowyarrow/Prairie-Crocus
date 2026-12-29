// html/scene3d/02l-water.js — the water of a pond, and the stones round it (V4.83, F394).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// A pond was one flat sheet of blue. Water has next to no colour of its own: at
// one's feet it is dark, with the bottom showing along the edge, and farther off
// it is whatever stands and shines behind it, upside down. So this draws those
// two, and how much of each by the angle it is seen at.
//
//   buildWater(sc)            what the yard's ponds reflect and how far each place
//                             on them is from its shore; before the surfaces
//   waterMat()                the material for a drawn pond (02c-site.js)
//   shoreBand(ring, w, t, up) its stones as one band, whose edge is the stones'
//
// What stands round a pond is mirrored as a painter would put it in: a crown, a
// spire, a tuft of blades, a wall and its roof, each at its own place, height and
// colour, so a cattail's image hangs from its foot. A mirror drawn by the camera
// would double what a frame costs for as long as a pond is in sight.
//
// How deep it looks is a look, and the same for every pond: no design records a
// depth, and none is said (P9).

const POND_WATER = {
  most: 20,                 // how many things round it are mirrored,
  near: 26,                 // of those this near its shore (m)
  deep: 0.8, shelf: 0.75,   // how deep it is drawn (m), and over how many metres from the edge
  reach: 1.6,               // farther from the edge than this (m) is all one
  green: { ever: 0x46583f, wood: 0x64803f, reed: 0x6c8c4c, dry: 0xb29c66, bare: 0x6d6157, trunk: 0x7d7468 },
};
Object.assign(GROUND_OF, {
  shore: { make: 'cobbles', size: 1.5, px: 1024, deep: 0.055, stones: 520, small: 1500, base: '#6f675a', heap: [150, 90, 56],
           tones: ['#a49b8e', '#8b867e', '#b3a591', '#97897c', '#74726d', '#a48c79', '#c0b6a6', '#7f7a80', '#9c7f70'] },
});
Object.assign(GROUND_LOOK, { shore: { of: 'shore', vary: [0.05, 0.12, 0.05], shine: 0.05, glow: 0, cut: true, shore: true, tint: [1.2, 1.19, 1.16], haze: true } });      // (a stream's go on into the haze, V5.14)
Object.assign(GROUND_MAKE, {
  // Stones the river rounded, as they are tipped round a pond: big ones over small.
  cobbles: (P, of, rng) => {
    const S = of.size, tones = of.tones.map(_gdRgb), lay = (n, r0, r1, z0, z1) => {
      const side = Math.round(Math.sqrt(n));
      for (let i = 0; i < side * side; i++) {
        const [x, y] = _gdPlace((i * 7919) % (side * side), side, S, rng), r = r0 + (r1 - r0) * Math.pow(rng(), 1.7), tone = tones[Math.floor(rng() * tones.length)];
        P.grain = [0, 0, 0.8]; _gdPebble(P, x, y, of.deep * (z0 + (z1 - z0) * rng()), r, tone, 0.82 + rng() * 0.36, rng);
      }
    };
    P.grain = [0, 0, 3]; _gdFloor(P, 8, () => 0, _gdRgb(of.base), () => 0.8);
    const [s0, b0] = of.radii || [[0.006, 0.016], [0.018, 0.05]];
    lay(of.small, ...s0, 0.02, 0.2); lay(of.stones, ...b0, 0.12, 0.34);
  },
});
// A rounded stone: a low dome, longer than wide.
function _gdPebble(P, x, y, z, r, col, light, rng) {
  const n0 = P.n, t0 = P.t, a = rng() * 6.283, sq = 0.6 + rng() * 0.35, tall = r * (0.55 + rng() * 0.3), n = 12, rings = [[0.35, 0.93], [0.72, 0.7], [0.94, 0.36], [1, 0]], c = Math.cos(a), s = Math.sin(a), off = Array.from({ length: n }, () => 0.93 + rng() * 0.14);
  const at = (u, v, h, nz) => { const px = u * r, py = v * r * sq, nx = u, ny = v / sq, l = Math.hypot(nx, ny) || 1, k = Math.sqrt(Math.max(0, 1 - nz * nz)); return P.at(x + px * c - py * s, y + px * s + py * c, z + tall * h, (nx * c - ny * s) / l * k, (nx * s + ny * c) / l * k, nz, col, light, u, v); };
  const top = at(0, 0, 1, 1); let was = null;
  for (const [q, h] of rings) {
    const now = []; for (let k = 0; k < n; k++) { const t = k / n * Math.PI * 2; now.push(at(Math.cos(t) * q * off[k], Math.sin(t) * q * off[k], h, Math.max(0.05, 1 - 0.95 * q * q))); }
    for (let k = 0; k < n; k++) { const j = (k + 1) % n; if (!was) P.tri(top, now[k], now[j]); else { P.tri(was[k], now[k], was[j]); P.tri(was[j], now[k], now[j]); } }
    was = now;
  }
  P.wrap(n0, t0, x, y, r * 1.2);
}

// ── the band of stones ──────────────────────────────────────────────────────

// A ring as `n` stops with the way out at each, across the two stretches it joins.
function _waterRing(ring) {
  const area = ring.reduce((s, p, i) => { const q = ring[(i + 1) % ring.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0), way = area > 0 ? ring : ring.slice().reverse();
  const pts = _stops(way.concat([way[0]]), 0.4).slice(0, -1), n = pts.length;
  return pts.map((p, i) => {
    const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n], one = (q, r) => { const dx = r[0] - q[0], dy = r[1] - q[1], l = Math.hypot(dx, dy) || 1; return [dy / l, -dx / l]; };
    const u = one(a, p), v = one(p, b), mx = u[0] + v[0], my = u[1] + v[1], l = Math.hypot(mx, my) || 1, k = Math.min(1.5, 1 / Math.max(0.4, (mx * v[0] + my * v[1]) / l));
    return [p[0], p[1], mx / l * k, my / l * k];
  });
}
// The same ring, `by` metres outside itself.
function ringOut(ring, by) { return _waterRing(ring).map(([x, y, nx, ny]) => [x + nx * by, y + ny * by]); }
function shoreBand(ring, wide, terrain, up) {
  const at = _waterRing(ring), n = at.length, pos = [], uv = [], idx = [];
  let run = 0;
  for (let i = 0; i <= n; i++) {
    const [x, y, nx, ny] = at[i % n], q = at[(i + 1) % n];
    // Never one width: a hand's breadth in and out as it goes.
    const a = i / n * Math.PI * 2, o = wide * (0.5 + 0.1 * Math.sin(a * 5 + 1.3) + 0.06 * Math.sin(a * 11)), w = wide * (0.5 + 0.12 * Math.sin(a * 4 + 0.4) + 0.05 * Math.sin(a * 13));
    for (const s of [-w, 0, o]) { const px = x + nx * s, py = y + ny * s; pos.push(px, groundHeightAt(px, py, terrain) + up, -py); uv.push(s < 0 ? -1 : s > 0 ? 1 : 0, run); }
    if (i < n) for (const k of [0, 1]) { const v = i * 3 + k; idx.push(v, v + 1, v + 3, v + 1, v + 4, v + 3); }
    run += Math.hypot(q[0] - x, q[1] - y);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx); geo.computeVertexNormals();
  return geo;
}
function buildShore(group, s, terrain, month) {
  const mat = typeof QUALITY !== 'undefined' && QUALITY > 0 ? siteMat('shore', month) : null;
  if (!mat || !mat.defines || !mat.defines.GD_SHORE) return false;
  const mesh = new THREE.Mesh(shoreBand(s.ring, s.shore_m, terrain, _SITE_LIFT_M * (SURFACE_LOOK.shore.rank + 1)), mat);
  mesh.name = 'shore'; mesh.receiveShadow = true; mesh.renderOrder = SITE_ORDER + SURFACE_LOOK.shore.rank;
  group.add(mesh);
  return true;
}

// ── what is round it ────────────────────────────────────────────────────────

const _WT = { uWtFar: { value: null }, uWtBox: { value: new THREE.Vector4() }, uWtA: { value: Array.from({ length: POND_WATER.most }, () => new THREE.Vector4()) },
              uWtB: { value: Array.from({ length: POND_WATER.most }, () => new THREE.Vector4()) }, uWtN: { value: 0 } };      // (and of the stones under it uWtStones, uWtStone: waterMat)

// Each as eight numbers. What is round: its place, half its width, its height, its
// colour, and what it is (0 blades, 1 a tree with a trunk, 2 a bush, 3 a spire; a
// half more where it is bare, a quarter where its bark is pale). What is long, a
// wall: its two ends, its colour, and 4 with its height as a share of 20 m; its
// roof is the darker top quarter.
const _WT_HSL = {};
function waterRound(sc, rings) {
  const out = [], hue = new THREE.Color(), bark = new THREE.Color(), far = (x, y) => Math.min(...rings.map((r) => { const e = _snowEdge([r], x, y, POND_WATER.near); return !e ? 99 : e.inside ? 0 : e.d; }));
  const put = (weight, a, colour, kind) => { hue.set(colour); out.push([weight, a, [hue.r, hue.g, hue.b, kind]]); };
  for (const p of (sc.plants || []).filter(standing)) {
    const h = (p.height_m || 0) * (p.season && p.season.up || 1), w = (p.canopy_m || 0.3) / 2, d = h > 0.18 ? far(p.x, p.y) : 99;
    if (d > POND_WATER.near || p.drawn && /floating|submerged/.test(p.drawn.body || '')) continue;
    const type = p.plant_type || '', look = p.season && p.season.look, bare = look === 'bare', ever = /evergreen/.test(p.foliage_type || ''), needle = p.leaf_shape === 'needle' || p.leaf_shape === 'scale';
    const colour = look === 'turning' && p.fall_color ? p.fall_color : bare ? POND_WATER.green.bare : look === 'dry' ? POND_WATER.green.dry : ever ? POND_WATER.green.ever : p.color || (/tree|shrub/.test(type) ? POND_WATER.green.wood : POND_WATER.green.reed);
    put(h * Math.max(w, 0.15) / Math.pow(d + 1.2, 1.4), [p.x, p.y, Math.max(w, 0.08), h], colour, (type === 'tree' ? (needle ? 3 : 1) : /shrub|vine/.test(type) ? 2 : 0) + (bare ? 0.5 : 0) + (type === 'tree' && p.bark_color && bark.set(p.bark_color).getHSL(_WT_HSL).l > 0.6 ? 0.25 : 0));
  }
  const wall = (a, b, h, colour) => { const d = Math.min(far((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), far(...a), far(...b)), l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (d < POND_WATER.near && l > 0.5) put(h * l * 0.4 / Math.pow(d + 1.2, 1.4), [...a, ...b], colour, 4 + Math.min(0.99, h / 20)); };
  for (const s of sc.buildings || []) if (s.kind !== 'canopy' && s.ring && s.ring.length > 2) s.ring.forEach((p, i) => wall(p, s.ring[(i + 1) % s.ring.length], s.height_m || 3, s.paint ? s.paint.siding : 0xcfcac0));
  for (const s of sc.lines || []) if ((s.points || []).length > 1 && (s.height_m || 0) > 0.3 && s.kind !== 'strip') for (let i = 1; i < s.points.length; i++) wall(s.points[i - 1], s.points[i], s.height_m, s.kind === 'hedge' ? 0x48603a : 0x8c7356);
  out.sort((a, b) => b[0] - a[0]); out.length = Math.min(out.length, POND_WATER.most);
  // What is nearest is in front.
  return out.map(([, a, b]) => [b[3] >= 4 ? far((a[0] + a[2]) / 2, (a[1] + a[3]) / 2) : far(a[0], a[1]), a, b]).sort((p, q) => p[0] - q[0]);
}

let _wtOf = '';                                        // the ponds the map of their edge (uWtFar) is of
function buildWater(sc) {
  if (typeof QUALITY === 'undefined' || QUALITY === 0 || seasonSnow(sc.month) || typeof groundSquare !== 'function') return null;
  const ponds = (sc.surfaces || []).filter((s) => s.kind === 'water' && s.ring && s.ring.length > 2).map((s) => Object.assign(_snowRing(s.ring), { shore: (s.shore_m || 0) / 2 }));
  if (!ponds.length) return null;
  // How far each place is from the stones at its edge, over all the ponds: kept while they are the same ones.
  const of = JSON.stringify(ponds);
  if (of !== _wtOf || !_WT.uWtFar.value) {
    const N = 192, x0 = Math.min(...ponds.map((r) => r.x0)), y0 = Math.min(...ponds.map((r) => r.y0)), w = Math.max(...ponds.map((r) => r.x1)) - x0, h = Math.max(...ponds.map((r) => r.y1)) - y0, data = new Uint8Array(N * N * 4);
    for (let j = 0, i = 0; j < N; j++) for (let k = 0; k < N; k++, i += 4) {
      const x = x0 + (k + 0.5) / N * w, y = y0 + (j + 0.5) / N * h; let d = 0;
      for (const r of ponds) { const e = _snowEdge([r], x, y, 0); if (e && e.inside) d = Math.max(d, e.d - r.shore); }
      data[i] = Math.min(255, Math.max(0, d) / POND_WATER.reach * 255); data[i + 3] = 255;
    }
    if (_WT.uWtFar.value) _WT.uWtFar.value.dispose();
    const t = _WT.uWtFar.value = new THREE.DataTexture(data, N, N); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
    _WT.uWtBox.value.set(x0, y0, 1 / w, 1 / h);
    _wtOf = of;
  }
  const round = waterRound(sc, ponds);
  round.forEach(([, a, b], i) => { _WT.uWtA.value[i].set(...a); _WT.uWtB.value[i].set(...b); });
  _WT.uWtN.value = round.length;
  return round;
}

// ── the water ───────────────────────────────────────────────────────────────

const _WT_PARS = `varying vec3 vWtW;
uniform sampler2D uWtFar, uWtStones, uGdWide, uGdShade; uniform vec4 uWtBox, uGdShadeBox, uWtA[ WT_MOST ], uWtB[ WT_MOST ]; uniform int uWtN; uniform float uWtStone, uTime, uWindAmp;
uniform vec3 uZenith, uHorizon, uSunGlow, uSunDir; uniform float uGlowAmt; uniform vec2 uStageC, uStageR;
vec3 wtN, wtV; float wtBack = 0.0, wtCalm = 0.0;
// The sky, as its dome is painted (01-core.js).
vec3 wtSky( vec3 d ) {
  float s = clamp( dot( d, normalize( uSunDir ) ), 0.0, 1.0 );
  return mix( uZenith, uHorizon, pow( 1.0 - clamp( d.y, 0.0, 1.0 ), 2.2 ) ) + uSunGlow * ( pow( s, 350.0 ) * 1.1 + pow( s, 24.0 ) * uGlowAmt );
}
// How deep it is drawn at a place, by how far that is from the edge.
float wtBottom( vec2 at ) { return WT_DEEP * ( 1.0 - exp( - texture2D( uWtFar, ( at - uWtBox.xy ) * uWtBox.zw ).r * WT_REACH / WT_SHELF * 1.3 ) ); }
// Which way the surface leans: long low waves and short ones, over calm places.
vec2 wtLean( vec2 m, float wide ) {
  vec4 slow = texture2D( uGdWide, m / 5.3 + uTime * vec2( 0.006, 0.004 ) ), quick = texture2D( uGdWide, m / 1.7 - uTime * vec2( 0.011, 0.017 ) );
  float amp = ( 0.25 + 0.75 * smoothstep( 0.4, 0.66, slow.r ) ) * ( 0.5 + 0.5 * uWindAmp ); wtCalm = 1.0 - amp;
  vec2 lean = vec2( 0.0 ), p = m + 0.06 * ( quick.gb - 0.5 );
  const float TAU = 6.2832;
  for ( int i = 0; i < 6; i ++ ) {
    float f = float( i ), a = 0.6 + f * 2.4, long_ = 0.62 * pow( 0.68, f );      // (which way each runs is the same all over: turned by a map it is that map's contours, V5.12)
    vec2 d = vec2( cos( a ), sin( a ) );
    lean += d * cos( TAU * ( dot( p, d ) / long_ + uTime * 0.4 / sqrt( long_ ) + 0.22 * quick.a + ( slow.g - 0.5 ) * ( 0.7 + 0.35 * f ) ) ) * 0.016 * smoothstep( 0.5, 0.2, wide / long_ );
  }
  return lean * amp;
}
// What stands round it, met by a line from \`p\` along \`r\`; \`left\` is how much of the sky is seen past it.
vec3 wtRound( vec3 p, vec3 r, vec3 light, out float left ) {
  vec2 o = vec2( p.x, - p.z ), dir = vec2( r.x, - r.z ); float l = max( length( dir ), 1e-4 ), rise = r.y / l; dir /= l;
  vec3 sum = vec3( 0.0 ); left = 1.0;
  for ( int i = 0; i < WT_MOST; i ++ ) {
    if ( i >= uWtN || left < 0.03 ) break;
    vec4 a = uWtA[ i ], b = uWtB[ i ]; vec2 to = a.xy - o; float there = 0.0, tone = 1.0;
    if ( b.w >= 4.0 ) {
      vec2 e = a.zw - a.xy; float over = dir.x * e.y - dir.y * e.x; if ( abs( over ) < 1e-5 ) continue;
      float t = ( to.x * e.y - to.y * e.x ) / over, s = ( to.x * dir.y - to.y * dir.x ) / over, tall = fract( b.w ) * 20.0, h = rise * t / tall; if ( t < 0.02 || s < 0.0 || s > 1.0 ) continue;
      there = 1.0 - smoothstep( 0.97, 1.0, h ); if ( tall > 2.6 ) tone = mix( 1.0, 0.32, smoothstep( 0.76, 0.79, h ) );
      vec2 n = normalize( vec2( e.y, - e.x ) ); if ( dot( n, dir ) > 0.0 ) n = - n; vec3 s3 = normalize( uSunDir ); tone *= 0.55 + 0.75 * max( 0.0, dot( n, vec2( s3.x, - s3.z ) ) );
    } else {
      float t = dot( to, dir ); if ( t < 0.02 ) continue;
      float u = ( to.x * dir.y - to.y * dir.x ) / a.z, h = rise * t / a.w; if ( abs( u ) > 1.25 || h > 1.12 ) continue;
      vec2 on = vec2( u * a.z, rise * t ); float kind = floor( b.w ), bare = step( 0.45, fract( b.w ) ) * 0.5, g; vec3 own = b.rgb;
      if ( kind < 0.5 ) {                                    // blades, from one foot
        g = texture2D( uGdWide, vec2( u * mix( 1.0, 0.55, h ) * a.z * 2.1 + a.x * 0.37, 0.1 + 0.05 * h ) ).a;
        there = smoothstep( 0.04, - 0.04, h - 1.5 * g * ( 1.0 - 0.5 * u * u ) ) * smoothstep( 1.0, 0.7, abs( u ) / mix( 0.55, 1.0, sqrt( clamp( h, 0.0, 1.0 ) ) ) ); tone = 0.7 + 0.6 * g;
      } else {
        g = texture2D( uGdWide, on / 1.9 + a.xy ).a * 0.6 + texture2D( uGdWide, on / 0.63 + a.yx ).a * 0.4;
        float edge = kind < 1.5 ? length( vec2( u, ( h - 0.62 ) / 0.4 ) ) : kind < 2.5 ? length( vec2( u, ( h - 0.5 ) / 0.52 ) ) : abs( u ) / max( 0.04, 1.04 - h ) + 0.12;
        there = smoothstep( 1.08, 0.84, edge + ( g - 0.5 ) * 1.5 ) * ( 1.0 - 1.4 * bare ); tone = 0.45 + 1.1 * g;
        if ( kind < 1.5 ) {
          float trunk = smoothstep( 0.05 * a.z + 0.05, 0.03 * a.z + 0.02, abs( on.x ) ) * step( h, 0.24 + 1.2 * bare );
          there = max( there, trunk ); own = mix( own, mix( vec3( 0.13, 0.11, 0.09 ), vec3( 0.6, 0.58, 0.54 ), step( 0.2, fract( b.w * 2.0 ) ) ), trunk ); tone = mix( tone, 1.0, trunk );
        }
      }
      b.rgb = own;
    }
    sum += b.rgb * tone * light * there * left; left *= 1.0 - there;
  }
  return sum;
}
`;
const _WT_MAP = `
vec2 wtM = vec2( vWtW.x, - vWtW.z ); wtV = normalize( cameraPosition - vWtW );
float wtWide = max( length( dFdx( wtM ) ), length( dFdy( wtM ) ) );
vec2 wtSlope = wtLean( wtM, wtWide ); wtN = normalize( vec3( - wtSlope.x, 1.0, wtSlope.y ) );
float wtCos = clamp( dot( wtN, wtV ), 0.02, 1.0 ); wtBack = 0.02 + 0.98 * pow( 1.0 - wtCos, 5.0 );
// Down through it: bent toward the upright, so the bottom stands higher than it lies; and on until it meets the bottom,
// which rises toward every shore (by how deep it is right under the surface, the far bank was drawn out into streaks: V5.12).
float wtDown = sqrt( 1.0 - ( 1.0 - wtV.y * wtV.y ) / 1.777 ), wtDeep = 0.0, wtOver = wtBottom( wtM ), wtWas = 0.0;
vec2 wtGo = - vec2( wtV.x, - wtV.z ) / 1.333 / wtDown - wtSlope * 1.4;
for ( int i = 1; i <= 9; i ++ ) {
  float z = float( i ) / 9.0 * WT_DEEP, left = wtBottom( wtM + wtGo * z ) - z;
  if ( left <= 0.0 ) { wtDeep = mix( wtWas, z, wtOver / max( wtOver - left, 1e-4 ) ); break; }
  wtDeep = wtWas = z; wtOver = left;
}
vec2 wtAt = wtM + wtGo * wtDeep;
vec3 wtStones = texture2D( uWtStones, wtAt * uWtStone ).rgb; float wtSilt = smoothstep( 0.05, 0.34, wtDeep + 0.16 * ( texture2D( uGdWide, wtAt / 1.1 ).a - 0.5 ) );
vec3 wtFloor = mix( wtStones * vec3( 0.62, 0.6, 0.5 ), vec3( 0.075, 0.062, 0.036 ), wtSilt * 0.85 );
vec3 wtLost = exp( - vec3( 3.4, 2.5, 3.7 ) * wtDeep * ( 1.0 / wtDown + 1.0 ) );
diffuseColor.rgb = ( wtFloor * wtLost + vec3( 0.016, 0.021, 0.012 ) * ( 1.0 - wtLost ) ) * ( 1.0 - wtBack );
`;
const _WT_LIT = `
{
  vec3 r = reflect( - wtV, wtN ); r.y = max( r.y, 0.012 ); r = normalize( r );
  float past; vec3 day = ambientLightColor, sunned = vec3( 1.0 );
#if NUM_HEMI_LIGHTS > 0
  day += hemisphereLights[ 0 ].skyColor * 0.8;
#endif
#if NUM_DIR_LIGHTS > 0
  day += directionalLights[ 0 ].color * 0.42;
#endif
  vec3 round = wtRound( vWtW, r, day * RECIPROCAL_PI, past ), back = round + wtSky( r ) * past;
  // The bank is a hand high, and the first thing a low line meets.
  vec2 off = ( wtM + normalize( vec2( r.x, - r.z ) + 1e-5 ) * 0.12 * length( r.xz ) / r.y - uWtBox.xy ) * uWtBox.zw;
  float bank = 1.0 - smoothstep( 0.0, 0.05, texture2D( uWtFar, off ).r );
  back = mix( back, vec3( 0.12, 0.11, 0.075 ) * day * RECIPROCAL_PI, bank ); past *= 1.0 - bank;
  outgoingLight += back * wtBack;
#if NUM_DIR_LIGHTS > 0
  // The sun itself, in every facet that leans the right way.
  vec3 to = inverseTransformDirection( directionalLights[ 0 ].direction, viewMatrix );
  outgoingLight += directionalLights[ 0 ].color * wtBack * past * 26.0 * pow( max( dot( r, to ), 0.0 ), 1400.0 );
#endif
}
`;
function waterMat() {
  const key = 'water|' + QUALITY; let mat = SITE_MATS[key];
  if (mat) return mat;
  const stones = groundSquare('shore'); if (!stones) return null;
  _gdWide();
  const its = { uWtStones: { value: stones.map }, uWtStone: { value: 1 / stones.size } };      // (one Detail's are not the other's)
  mat = SITE_MATS[key] = new THREE.MeshLambertMaterial(Object.assign({ side: THREE.DoubleSide }, _sitePulled()));
  mat.userData.look = 'water'; mat.userData.water = true;
  mat.defines = { WT_MOST: POND_WATER.most, WT_REACH: POND_WATER.reach.toFixed(2), WT_DEEP: POND_WATER.deep.toFixed(2), WT_SHELF: POND_WATER.shelf.toFixed(2) };
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, GROUND_U, _STAGE_U, _WT, its, skyU, { uTime: windUniforms.uTime, uWindAmp: windUniforms.uWindAmp });
    shader.vertexShader = 'varying vec3 vWtW;\n' + shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvWtW = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
    shader.fragmentShader = _WT_PARS + shader.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n' + _WT_MAP)
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz );')
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= texture2D( uGdShade, ( wtM - uGdShadeBox.xy ) * uGdShadeBox.zw ).r;')
      .replace('#include <opaque_fragment>', _WT_LIT + '#include <opaque_fragment>')
      .replace('#include <fog_fragment>', '#ifdef USE_FOG\ngl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, smoothstep( uStageR.x, uStageR.y, distance( vWtW.xz, uStageC ) ) );\n#endif\n#include <fog_fragment>');      // (as the ground it lies in, V5.14)
  };
  mat.customProgramCacheKey = () => 'water' + QUALITY;
  return mat;
}

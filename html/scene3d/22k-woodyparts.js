// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── A tree's or a shrub's parts, made by hand (V4.57, F369) ─────────────────
//
// The owner, 22 December 2026: *"The trees and shrubs work is very important
// as is the remaining most common edmonton plants"*. The design is
// docs/plans/woody-by-hand/design.md; this chunk is its first increment.
//
// A herb made by hand is drawn whole by its own model (15j-byhand.js). A
// shrub of four metres cannot be: its crown is thousands of leafy shoots. So
// a woody plant keeps the body the app already grows for it (03d-woody.js,
// 03e-crowns.js: its stems, its branches, its leafy shoots as cut-out cards)
// and its species gets a **model** that says what stands ON that body: its
// **parts**. A part is what the owner's notes on the woody plants are about:
// a blossom cluster, a string of fruit, a catkin on its twig. It is built
// with the herbs' own pen (handPen and the shapes), at its true size, and
// this layer sets one on the end of each of the crown's own twigs, turned the
// way that twig runs or hanging plumb from it, through its year.
//
// What the general layers could not do, and this does:
//   * **a part knows its twig.** The body says where each twig ends AND where
//     it starts (woodySites). Flower cards knew only the end: clusters stood
//     upright in the air beside their shoots, and catkins hung off nothing;
//   * **near the eye a part is itself**, in full within WOODY_PARTS.whole and
//     in a lighter build to the distance at which the general clusters change
//     (NEAR_BLOOMS.reach, so a made shrub and its neighbour change together),
//     inside a budget of triangles. **Beyond that it is a picture of
//     itself**: the herbs' own picture-taker (15ia-handcards.js) photographs
//     the part once, and two crossed cards carry two of its side views. The
//     picture stands where the part stands, on the same axis, at the same
//     size, and is collapsed in its own shader (`aGone`) and never moved;
//   * **it rides with its leaves.** A part and its picture are moved as the
//     point of the crown they sit on is moved by the wind (01b-surface.js
//     applyWindShader's `host`), where a blossom card stood still among
//     swinging leaves;
//   * **it is as much larger than life as its plant's leaves are** (the
//     owner's answer to the design's question 2: "enlarged to match"), which
//     since V4.64 is not at all: a crown's cards show whole branch ends at
//     their true size (22d-woodysprays.js; `plan.gain` is 1), and a part is
//     its true size among them. WOODY_PARTS.size is the rule as one number,
//     for a crown whose leaves are still drawn larger;
//   * **the crown's own cards are photographed with it on** (`woodyWorn`,
//     below): a card shows a dozen shoots and one part stands on it, so the
//     others' blossom and berries are in the picture.
//
// A model is a row of WOODY_MODELS, set by a family's chunk (22m-cherries.js
// is the first; every chunk between this one and 23-pond.js is a family's):
//
//   { key: 'prunus virginiana',          // the first two words of the scientific name, lower case
//     makes: { flowers: true, fruit: true },   // the general layers it stands in for
//     kinds: ['female', 'male'],         // only where one plant differs from the next (below)
//     kindOf(p, h),                      // which of them plant `p` is; without it, by `h` alone
//     spread: 1,                         // the share of its twig ends, outermost first, that its parts are dealt
//                                        // evenly over; without it they take the outermost ones and no others
//     over: 0.5,                         // its parts only above this share of its height (a spruce's cones)
//     parts: [ part, … ] }
//
// and a part:
//
//   { name: 'raceme',
//     len: 0.095, wid: 0.06,             // the box it is built in, metres at life size
//     variants: 3,                       // builds that differ
//     slopes: [-0.2, 0.3, 0.75],         // the slopes of a twig, radians up from level, it is built for: catkins
//                                        // hang plumb from a twig whatever way it runs, and a part lies along
//                                        // one. Builds come in runs of that many (variants 6 is each of these
//                                        // twice), and each twig gets one for the slope nearest its own (V4.71);
//                                        // without it they go turn and turn about
//     far: 'cross',                      // its picture: two side views crossed; 'plate' a top view and a side
//     tile: 128,                         // texels a side of one picture; a thin part asks for more
//     stage(p, month, kind),             // '' when it is not carried, else a word its builder knows
//     lasting: true,                     // it stays on its plant for years (a cone, a juniper's berry): never '',
//                                        // and what changes with the month is how old this year's are
//     keeps: true,                       // its fruit is dry and hangs on the bare twigs until the plant flowers again (a
//                                        // maple's keys): `held` past the months on record, by its photographs
//     alike: ['bud'],                    // stages in which every kind carries the same: built once, told no kind
//     sit: { share: 0.5, most: 700,      // of the plant's twig ends, outermost first (or `spread`)
//            how: 'along' | 'hang' | 'up',      // its own axis: along its twig, plumb down, plumb up
//            back: 0,                    // how far back from the twig's end its foot is, in its own lengths
//            ends: 0.5,                  // of the shoots in a crown's picture of a branch end, the share that carry one
//            twig: 'whole' | 'beside' }, // there, a part that is itself a length of twig: cut to a shoot's length, in its place or along it
//     build(B, o) }                      // the kit's pen; o: {stage, v, H, W, rnd, kind}
//
// `share`, `most`, `how`, `back`, `ends` and `twig` may each be a function of (stage, kind).
//
// **A plant's kind** (the owner, 22 December 2026, of the willows and poplars
// that carry male and female on separate plants: *"get both sexes made and
// mix them"*). A model that names `kinds` has every plant be one of them, by
// where it stands (woodyKindOf): the same plant is the same kind from one
// scene to the next, and two side by side may differ. The layer works a
// plant's kind out once, hands it to each part's stage and build and to its
// `sit` functions, and keeps it in what a part's geometry and its picture are
// kept by. A model with no `kinds` is handed '' and is untouched by any of it.
// (A plant at the scene's origin, where every picture tool stands its one
// plant, is the first kind its model lists.)
// **A builder's frame**: metres, true size, its foot at the origin; +y is its
// own axis. Along its twig, -z is the side toward the ground, so a builder
// bends toward -z to droop. Hanging or standing, +z is the way out from the
// plant. `back: 1` lays a part wholly along its twig, ending where the twig
// ends (a willow's catkins on their own twig); 0 stands it on the twig's end.
//
// A part's year comes from the plant's own months (woodyYear), never from a
// month's number. A model is the plant's botanical form and nothing of its
// uses or its meaning to any people (P12).
//
// Estimates, stated (P9): every number of WOODY_PARTS. What a part shows is
// read off photographs, and its chunk says which.

const WOODY_MODELS = {};             // 'genus species' -> its model, set by the families' chunks
const WOODY_PARTS = {
  size: 1,                           // of how much larger than life its plant's leaves are drawn, the share a
                                     // part takes: 1 as much as they, 0 its true size whatever they are
  reach: null,                       // metres from the eye a part is itself, by Detail: null as the flower
                                     // clusters' (NEAR_BLOOMS.reach); a picture tool sets its own
  most: 900,                         // pictures of parts one plant carries (four triangles each)
  tris: [0, 45000, 100000],          // triangles the parts near the eye may spend together, by Detail
  full: 0.35,                        // the share of those the full builds may take; the rest buys lighter ones
  whole: [0, 1.0, 1.4],              // metres from the eye within which a part is its full build
  near: 600,                         // parts that are themselves at once, whatever the budget would buy
  pool: [0, 256, 32],                // of one kind, stage and variant at once: lighter builds, full ones
  keep: 1.15, every: 160,            // as NEAR_BLOOMS: one already itself stays a little longer; ms between choices
  cone: 0.33, beside: 6,             // in front of the eye counts nearer
  tile: 128, aniso: 4,               // texels a side of one picture, where a part does not say; how many looks along a long one's (V5.19: a spike was a plank)
  edge: [0.15, 0.42],                // a picture's cover from the first of these to the second is none to all:
                                     // steeper than a herb's card's (HAND_CARD.edge), for a part is small and
                                     // sparse, and at half cover a string of berries across a yard was a grey ghost
  sheets: 12,                        // megabytes of pictures kept that the standing scene is not drawn with (28g-ahead.js aheadMayKeep)
  order: 0.5,                        // drawn after every leaf, kind by kind: a flower as far off as the leaf it sits on
                                     // is over it, whichever of their materials was made first (V4.86)
};

// The species' model whatever its body: none made; Stylised, a diagram all
// the way down; or `by_rule` on the plant, a probe's and a picture tool's
// switch (15j-byhand.js handModelFor has the same three).
function _wpModel(p) {
  if (!p || p.by_rule || (typeof STYLISED !== 'undefined' && STYLISED)) return null;
  return WOODY_MODELS[(p.species || '').toLowerCase()] || null;
}

// The model a plant's parts are drawn by, or null: any of the above, or a
// plant with no body of its own to carry them (an unread row keeps the baked
// figure and the general layers, exactly as before).
function woodyModelFor(p) {
  const model = _wpModel(p);
  if (!model) return null;
  const own = (typeof woodyKeyFor === 'function' && woodyKeyFor(p))
    || (typeof crownKeyFor === 'function' && crownKeyFor(p))
    || (typeof vineReadFor === 'function' && vineReadFor(p));
  return own ? model : null;
}

// A number from 0 up to 1 from where a plant stands, to the decimetre: the
// same from one scene build to the next, and never the same along a row (the
// hash that turns its body is of the same kind: 04-quality.js indHash). Pure.
function woodyPlace(p) {
  let h = (Math.imul(Math.round((p.x || 0) * 10), 73856093) ^ Math.imul(Math.round((p.y || 0) * 10), 19349663)) >>> 0;
  h = Math.imul(h ^ (h >>> 15), 2246822519) >>> 0;
  h = Math.imul(h ^ (h >>> 13), 3266489917) >>> 0;
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

// Which of its model's `kinds` plant `p` is, or '' where the model names
// none: the model's own `kindOf(p, h)` where it has one, else by `h` alone,
// an even share to each. `h` is woodyPlace's. A plant marked `woody_kind` is
// that kind, where its model names it: a picture tool's switch, as `by_rule`
// is (tools/hand_models/shoot.py --kind), so a sheet can show each of them.
// Nothing in the app sets it.
function woodyKindOf(p) {
  const model = _wpModel(p), kinds = model && model.kinds;
  if (!kinds || !kinds.length) return '';
  if (p.woody_kind && kinds.indexOf(p.woody_kind) >= 0) return p.woody_kind;
  const h = woodyPlace(p), kind = model.kindOf ? model.kindOf(p, h) : kinds[Math.min(kinds.length - 1, Math.floor(h * kinds.length))];
  return kinds.indexOf(kind) >= 0 ? kind : kinds[0];
}

// What the kit's handGeometry is handed for one part of one kind of plant: a
// key of its own, and the part's builder told the kind (`o.kind`).
const _WP_KITS = new Map();
function _wpKit(model, part, kind) {
  const key = model.key + '/' + part.name + (kind ? '/' + kind : '');
  let kit = _WP_KITS.get(key);
  if (!kit || kit.part !== part) {
    kit = { key: key, part: part, build: (B, o) => part.build(B, Object.assign(o, { kind: kind || '' })) };
    _WP_KITS.set(key, kit);
  }
  return kit;
}

// A plant's year for its parts, from its own recorded months:
// `bloom` and `fruit` are where `month` falls in its flowering and in its
// fruit (handPhase, 15j-byhand.js: 0 its first month, 1 its last, under 0
// before, over 1 after; null where none is recorded); `held`, the months
// after its fruit that it keeps it (15d-woodyfruit.js fruitInSeason's rule);
// `bare`, its leaves down; `look`, the season's word for it.
function woodyYear(p, month) {
  const ph = (a, b) => (a ? handPhase(month, a, b || a) : null);
  const fruit = ph(p.fruit_start, p.fruit_end), until = p.fruit_held_until || 0;
  const after = until && p.fruit_end ? handPhase(month, p.fruit_end % 12 + 1, until) : -1;
  const inFruit = fruit !== null && fruit >= 0 && fruit <= 1;
  const untilAt = until && p.fruit_start ? handPhase(until, p.fruit_start, p.fruit_end || p.fruit_start) : -1;
  return {
    bloom: ph(p.bloom_start, p.bloom_end), fruit: fruit,
    held: !inFruit && after >= 0 && after <= 1 && !(untilAt >= 0 && untilAt <= 1),
    bare: typeof leafless === 'function' ? !!leafless(p, month) : !!(p.season && p.season.look === 'bare'),
    look: (p.season && p.season.look) || '',
  };
}

// ── where a part sits ───────────────────────────────────────────────────────
let _wpT = null;                     // scratch, made when first wanted (Node evaluates this chunk without them)
function _wpTmp() {
  return _wpT || (_wpT = { M: new THREE.Matrix4(), N: new THREE.Matrix4(), q: new THREE.Quaternion(), a: new THREE.Vector3(),
                           b: new THREE.Vector3(), s: new THREE.Vector3(), X: new THREE.Vector3(),
                           Y: new THREE.Vector3(), Z: new THREE.Vector3(), up: new THREE.Vector3(0, 1, 0),
                           F: new THREE.Vector3(), white: new THREE.Color(1, 1, 1) });
}

// The twig ends of plant `p` this month, carried into the scene by the frame
// its body was placed in (22-vines.js vineHostOf), outermost first, `most`
// of them at the most: the leafy shoots' in leaf, the bare twigs' out of
// leaf. (`spread`: evenly from that share of them, which is 1 for the whole
// crown. A plant carries WOODY_PARTS.most parts and a tree has six times as many
// shoots: outermost first, its top was in flower and everything at eye level was
// bare, V4.62. Each end has its turn once, in steps of the golden section of
// their number, so the first so many, however many, lie evenly among the rest.
// `over`: only those above that share of the plant's height, as a spruce's cones, V4.65.)
// They come as numbers, WP_END to an end, in one sheet that the next call
// writes over (a park has sixty thousand of them, and an object to each was a
// third of a second of clearing up inside a slider's step, V4.86): the end's
// x, y, z; the way its twig runs; the twig's length; ox, oz, the level way out
// from the plant there; the end in the plant's own frame, ux uy uz, and from
// there back to the twig's foot, vx vy vz; whether it is known (in leaf) where
// on the wood the whole of that twig starts, and where; and whether its card's
// lie is, and that: the way along it, and the way it faces, in the yard's axes.
// With them `n`, how many, `gain` (how much larger than life the leaves are
// drawn), `twig` (its leaves' row's word for one: 22c-leafrows.js), `scale`
// (how much larger the body stands than it was built), `wind` (how stiff the
// plant is where they sit), `host` (aHost's four numbers) and `gy` (the
// ground under it). Null for a plant with no body that says where its twigs are.
const WP_END = 26, WP_SITE = 18;
let _wpSheet = new Float64Array(0);
// A body's ends as its geometry has them, WP_SITE numbers to each and read once: the end, the twig's foot, its
// length, whether and where that twig starts, and whether and how its card lies. `over`: those above that share of it.
const _wpSeen = new WeakMap();
function _wpSites(sites, over) {
  const kept = _wpSeen.get(sites) || {}, key = over || 0;
  if (!kept[key]) {
    const top = over ? sites.reduce((m, s) => Math.max(m, s.y), 0) : 0, some = over ? sites.filter((s) => s.y > over * top) : sites;
    const a = kept[key] = new Float64Array(some.length * WP_SITE);
    some.forEach((s, i) => a.set([s.x, s.y, s.z, s.fx, s.fy, s.fz, s.len, ...(s.root ? [1, ...s.root] : [0, 0, 0, 0]), ...(s.T ? [1, ...s.T, ...s.N] : [0, 0, 0, 0, 0, 0, 0])], i * WP_SITE));
    _wpSeen.set(sites, kept);
  }
  return kept[key];
}
function partEnds(p, month, most, spread, over) {
  const host = typeof vineHostOf === 'function' ? vineHostOf(p) : null;
  if (!host || !host.geos || !host.geos.length) return null;
  const bare = woodyYear(p, month).bare;
  let geo = null;
  for (const g of host.geos) if (!geo && g.userData && !g.userData.woody === bare && g.userData.sites) geo = g;
  if (!geo || !geo.userData.sites.length) return null;
  const st = _wpSites(geo.userData.sites, over), total = st.length / WP_SITE;
  if (!total) return null;
  const T = _wpTmp(), all = Math.ceil(total * (spread || 1)), n = Math.min(all, most == null ? all : most);
  T.q.setFromAxisAngle(T.up, host.rotY);
  T.M.compose(T.a.set(host.x, host.gy, host.z), T.q, T.s.set(host.sxz, host.sy, host.sxz));
  const reach = geo.userData.reach || 1;     // a tree's leaves end short of their card's end (03e-crowns.js)
  if (_wpSheet.length < n * WP_END) _wpSheet = new Float64Array(n * WP_END * 2);
  const at = _wpSheet;
  let grown = 0, counted = 0, o = 0;
  const step = spread ? _wpStep(all) : 1;
  // (By hand and not by three.js's own words for it: a park has sixty thousand of them, and they wait inside a slider's step.)
  const m = T.M.elements, qx = T.q.x, qy = T.q.y, qz = T.q.z, qw = T.q.w;
  const put = (i, x, y, z) => { at[i] = m[0] * x + m[4] * y + m[8] * z + m[12]; at[i + 1] = m[1] * x + m[5] * y + m[9] * z + m[13]; at[i + 2] = m[2] * x + m[6] * y + m[10] * z + m[14]; };
  const turned = (i, x, y, z) => {           // (Vector3.applyQuaternion)
    const tx = 2 * (qy * z - qz * y), ty = 2 * (qz * x - qx * z), tz = 2 * (qx * y - qy * x);
    at[i] = x + qw * tx + qy * tz - qz * ty; at[i + 1] = y + qw * ty + qz * tx - qx * tz; at[i + 2] = z + qw * tz + qx * ty - qy * tx;
  };
  const k = 1 - reach;                            // (nothing, to the last bit, where the leaves fill their card)
  for (let i = 0; i < n; i++) {
    const q = i * step % all * WP_SITE;
    put(o, st[q], st[q + 1], st[q + 2]); put(o + 3, st[q + 3], st[q + 4], st[q + 5]);
    let x = at[o], y = at[o + 1], z = at[o + 2];
    const fx = at[o + 3], fy = at[o + 4], fz = at[o + 5], dx = x - fx, dy = y - fy, dz = z - fz, len = _lbLen(dx, dy, dz);
    if (!(len > 1e-6)) continue;
    if (st[q + 6] > 1e-6) { grown += len / st[q + 6]; counted++; }
    x += (fx - x) * k; y += (fy - y) * k; z += (fz - z) * k;
    const ox = x - host.x, oz = z - host.z, out = _lbLen2(ox, oz), vx = st[q + 3] - st[q], vy = st[q + 4] - st[q + 1], vz = st[q + 5] - st[q + 2];
    at[o] = x; at[o + 1] = y; at[o + 2] = z; at[o + 3] = dx / len; at[o + 4] = dy / len; at[o + 5] = dz / len; at[o + 6] = len * reach;
    at[o + 7] = out > 1e-6 ? ox / out : 1; at[o + 8] = out > 1e-6 ? oz / out : 0;
    at[o + 9] = st[q] + vx * k; at[o + 10] = st[q + 1] + vy * k; at[o + 11] = st[q + 2] + vz * k; at[o + 12] = vx * reach; at[o + 13] = vy * reach; at[o + 14] = vz * reach;
    at[o + 15] = st[q + 7]; at[o + 19] = st[q + 11];
    if (st[q + 7]) put(o + 16, st[q + 8], st[q + 9], st[q + 10]);
    if (st[q + 11]) { turned(o + 20, st[q + 12], st[q + 13], st[q + 14]); turned(o + 23, st[q + 15], st[q + 16], st[q + 17]); }
    o += WP_END;
  }
  // How far the plant bends where its parts sit: as its wood does, and its leaves (04-quality.js SWAY).
  const wind = MAT_PRESETS.bark.wind;
  return { n: o / WP_END, at: at, total: total, gain: geo.userData.gain || 1, scale: counted ? grown / counted : 1,
           twig: geo.userData.sprig ? geo.userData.sprig.row.twig : null,
           bare: bare, wind: wind, host: [host.x, host.z, host.rotY, host.sxz], gy: host.gy };
}
// The same with an object to each, by those names (`root` and `lies` null where not known): for a test, a probe
// and the photographing tool.
function partFrames(p, month, most, spread, over) {
  const F = partEnds(p, month, most, spread, over), names = ['x', 'y', 'z', 'dx', 'dy', 'dz', 'len', 'ox', 'oz', 'ux', 'uy', 'uz', 'vx', 'vy', 'vz'];
  if (!F) return null;
  F.frames = Array.from({ length: F.n }, (_, i) => {
    const e = Array.from(F.at.subarray(i * WP_END, (i + 1) * WP_END)), fr = {};
    names.forEach((name, j) => { fr[name] = e[j]; });
    fr.root = e[15] ? e.slice(16, 19) : null; fr.lies = e[19] ? [e.slice(20, 23), e.slice(23, 26)] : null;
    return fr;
  });
  return F;
}

// Which of a part's builds a twig gets that climbs `dy` in every one of its
// own length (under 0, it dips): `turn` counts the twigs, and they go turn and
// turn about, among the builds for the slope nearest this one's where a part has
// `slopes`.
function partVariant(part, dy, turn) {
  const n = Math.max(1, part.variants || 1), S = part.slopes;
  if (!S) return turn % n;
  const el = Math.asin(Math.max(-1, Math.min(1, dy)));
  let b = 0;
  for (let i = 1; i < S.length; i++) if (Math.abs(S[i] - el) < Math.abs(S[b] - el)) b = i;
  return b + S.length * (turn % Math.max(1, Math.floor(n / S.length)));
}

// The step nearest the golden section of `n` that comes to every one of `n` places in a ring.
const _wpSteps = new Map();
function _wpStep(n) {
  const apart = (a, b) => { while (b) { const c = a % b; a = b; b = c; } return a === 1; };
  if (!_wpSteps.has(n)) { let s = Math.max(1, Math.round(n * 0.618034)); while (!apart(s, n)) s++; _wpSteps.set(n, s); }
  return _wpSteps.get(n);
}

// The matrix of a part `size` long at frame `fr`, into `m`: its own axis
// along its twig, plumb down or plumb up as `how` says, its foot `back` of
// its own length back along the twig from the end and never past the twig's
// start. Returns how far back that is, as a share of the twig.
function _wpPlace(m, fr, how, back, size) {
  const T = _wpTmp(), X = T.X, Y = T.Y, Z = T.Z;
  if (how === 'hang') Y.set(0, -1, 0);
  else if (how === 'up') Y.set(0, 1, 0);
  else Y.set(fr.dx, fr.dy, fr.dz);
  // Along its twig, +z is the sky's side of it (so -z is the ground's); a
  // twig that stands plumb, and a part that hangs or stands, face out.
  if (how !== 'hang' && how !== 'up') Z.set(-Y.x * Y.y, 1 - Y.y * Y.y, -Y.z * Y.y);
  if (how === 'hang' || how === 'up' || Z.lengthSq() < 0.003) Z.set(fr.ox, 0, fr.oz);
  X.crossVectors(Y, Z).normalize();
  Z.crossVectors(X, Y).normalize();
  const b = Math.min(Math.max(0, back) * size, fr.len);
  m.makeBasis(X, Y, Z);
  m.setPosition(fr.x - fr.dx * b, fr.y - fr.dy * b, fr.z - fr.dz * b);
  m.scale(T.s.set(size, size, size));
  return b / fr.len;
}

// ── the twig it stands on ───────────────────────────────────────────────────
// In leaf a crown's twigs are in its cards' pictures, and a card draws in to its
// foot for as long as the eye is in its plane (22f-spraylook.js): a string of
// flowers was left hanging from nothing, a hand's breadth clear of the shrub
// (V4.72). So a part near the eye brings its own: a taper from where that twig
// leaves the wood to where the part stands, its middle a little out of line. It
// is kept in the part's own frame, and whatever moves the part moves it.
const _WP_TWIG = { geo: null, tris: 16 };
function _wpTwigGeo() {
  if (_WP_TWIG.geo) return _WP_TWIG.geo;
  const pos = [], nrm = [], col = [], idx = [], sides = 4;
  [[0, 1, 0], [0.5, 0.75, 3.2], [1, 0.47, 0]].forEach(([y, r, off], k) => {
    for (let i = 0; i < sides; i++) {
      const a = i * 2 * Math.PI / sides, x = Math.cos(a), z = Math.sin(a), n = sides * k + i, m = sides * k + (i + 1) % sides;
      pos.push(off + r * x, y, r * z); nrm.push(x, 0, z); col.push(1, 1, 1, 0);          // (no light goes through it; four, so that it is drawn by the parts' own program)
      if (k < 2) idx.push(n, n + sides, m, m, n + sides, m + sides);
    }
  });
  const g = _WP_TWIG.geo = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
  g.setIndex(idx);
  return g;
}
// A part's root as its bucket keeps it, into `out` at `a`: where it is in the part's own
// frame `e` (turned, moved, and `size` long), and how thick the twig is at it.
function _wpRoot(out, a, e, rx, ry, rz, r, size) {
  const x = rx - e[12], y = ry - e[13], z = rz - e[14], s2 = size * size;
  for (let k = 0; k < 3; k++) out[a + k] = (x * e[k * 4] + y * e[k * 4 + 1] + z * e[k * 4 + 2]) / s2;
  out[a + 3] = 1.5 * r / size;
}
// And the twig from it to the part's foot, in that frame.
function _wpTwigAt(m, x, y, z, r) {
  const T = _wpTmp();
  T.Y.set(-x, -y, -z);
  T.X.set(T.Y.z, 0, -T.Y.x);
  if (T.X.lengthSq() < 1e-9) T.X.set(1, 0, 0);
  T.X.normalize(); T.Z.crossVectors(T.X, T.Y).normalize();
  m.makeBasis(T.X.multiplyScalar(r), T.Y, T.Z.multiplyScalar(r));
  return m.setPosition(x, y, z);
}

// ── which parts near the eye are themselves ─────────────────────────────────

// `near`: the parts within reach, nearest first, each {d2: its distance from
// the eye, squared; full and light: the triangles of its two builds}. One
// number back for each: 2 itself in full, 1 itself in its lighter build, 0
// its picture. A part within `whole` metres is built in full while the full
// builds have spent under WOODY_PARTS.full of `budget`; any other in its
// lighter build while the budget lasts; and the first that does not fit, and
// every one beyond it, stays a picture. Pure: the test runs it under Node.
function partChoice(near, budget, whole) {
  const out = new Array(near.length).fill(0), w2 = whole * whole, most = budget * WOODY_PARTS.full;
  let spent = 0, full = 0;
  for (let i = 0; i < near.length; i++) {
    const c = near[i];
    if (c.d2 <= w2 && full + c.full <= most && spent + c.full <= budget) { out[i] = 2; spent += c.full; full += c.full; }
    else if (spent + c.light <= budget) { out[i] = 1; spent += c.light; }
    else break;
  }
  return out;
}

// ── a part's picture ────────────────────────────────────────────────────────
const _WP_SHEETS = new Map();        // key -> {geo, mat, pic, px, key, used, built}

// Two cards crossed on the part's own axis, each showing the picture taken
// square to it (from +z, and from +x); or, for a part that lies flat
// ('plate'), one side and the view from above at `lie`. In the part's own
// units, as its geometry is. The sheet is those two pictures side by side
// (V4.61: it was the herbs' nine, of which seven were never seen).
function _wpViews(R, y0, y1, px, far) {
  const mid = (y0 + y1) / 2, side = { up: 0, y: 0, side: px, at: mid, box: [-R, R, y0 - mid, y1 - mid] };
  return [Object.assign({ az: 0, x: 0 }, side),
          far === 'plate' ? { az: 0, up: Math.PI / 2, x: px, y: 0, side: px, at: mid, box: [-R, R, -R, R] }
                          : Object.assign({ az: 1.5 * Math.PI, x: px }, side)];
}
function _wpCards(R, y0, y1, px, far) {
  const m = 2 / px, k = 1 - 2 * m, pos = [], uv = [], nrm = [], idx = [];
  const mid = (y0 + y1) / 2, hh = (y1 - y0) / 2 * k, r = R * k;
  // Corners in order: u0v0, u1v0, u1v1, u0v1. Its normal is the way its picture was taken from.
  const quad = (corners, tile, to) => {
    const base = pos.length / 3, where = [[0, 0], [1, 0], [1, 1], [0, 1]];
    corners.forEach((p, i) => {
      pos.push(p[0], p[1], p[2]);
      nrm.push(to[0], to[1], to[2]);
      uv.push((tile + m + where[i][0] * k) / 2, m + where[i][1] * k);
    });
    idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
  };
  quad([[-r, mid - hh, 0], [r, mid - hh, 0], [r, mid + hh, 0], [-r, mid + hh, 0]], 0, [0, 0, 1]);
  if (far === 'plate') {
    const lie = y0 + (y1 - y0) * 0.85;
    quad([[-r, lie, r], [r, lie, r], [r, lie, -r], [-r, lie, -r]], 1, [0, 1, 0]);
  } else {
    quad([[0, mid - hh, r], [0, mid - hh, -r], [0, mid + hh, -r], [0, mid + hh, r]], 1, [1, 0, 0]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(nrm), 3));
  g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2));
  g.setIndex(idx);
  return g;
}

// The pictures' material: lit as the herbs' cards are, by which way each leaf
// and petal in the picture faces (15ia-handcards.js: handCardLit; seen from
// behind, a picture is its own mirror image, and what faced its front faces
// its back); drawn by the picture's cover where the canvas keeps several
// samples a pixel and as dots where it keeps one (V4.56, V4.61); collapsed
// where the part itself is drawn (`aGone`); and moved with the point of the
// plant it sits on.
function _wpPictureMaterial(pic, soft) {
  const E = WOODY_PARTS.edge, f = (v) => Number(v).toFixed(4);
  const mat = new THREE.MeshLambertMaterial({ map: pic.map, alphaToCoverage: soft, side: THREE.DoubleSide });
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uHdFaces = { value: pic.faces };
    shader.vertexShader = `attribute float aGone;
attribute vec3 aIn, aAlong, aFace;           // from this part to its leaves' foot, and how their card lies: along its twig, and out of it
${spSeen()}varying vec3 vWpRight, vWpUp, vWpOut;        // the picture's right, its up, and out of it, to the eye
` + shader.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
#ifdef USE_INSTANCING
  mat3 wpTurn = mat3( modelViewMatrix ) * mat3( instanceMatrix );
  vec3 wpUp = normal.y > 0.5 ? vec3( 0.0, 0.0, - 1.0 ) : vec3( 0.0, 1.0, 0.0 );
  vWpRight = normalize( wpTurn * cross( wpUp, normal ) ); vWpUp = normalize( wpTurn * wpUp ); vWpOut = normalize( wpTurn * normal );
#endif
  transformed *= 1.0 - aGone;`);
    handCardLit(shader);
    shader.fragmentShader = 'varying vec3 vWpRight, vWpUp, vWpOut;\n' + shader.fragmentShader.replace('#include <map_fragment>', `
  vec4 wpC = texture2D( map, vMapUv );
#ifdef ALPHA_TO_COVERAGE
  float wpA = clamp( ( wpC.a - ${f(E[0])} ) / ${f(E[1] - E[0])}, 0.0, 1.0 );
  if ( wpA < 0.02 ) discard;
#else
  float wpA = 1.0;
  if ( wpC.a < 0.02 + 0.96 * fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) ) discard;
#endif
  diffuseColor *= vec4( wpC.rgb / ( wpC.a * ${f(HAND_CARD.room)} ), wpA );
  vec3 wpWay = hdWhichWay( vMapUv, dFdx( vMapUv ), dFdy( vMapUv ) );
  hdFacing = vWpRight * wpWay.x + vWpUp * wpWay.y + vWpOut * ( gl_FrontFacing ? wpWay.z : - wpWay.z );`);
    // 01b-surface.js: the host's sway, whole. And where its leaves have drawn in to their twig, it has gone in with them.
    applyWindShader(shader, 0, 1, true, `  if ( dot( aAlong, aAlong ) > 0.0 ) {
    vec3 cN = normalize( aFace - aAlong * dot( aFace, aAlong ) ), cEye = - ( modelViewMatrix * vec4( instanceMatrix[ 3 ].xyz + aIn, 1.0 ) ).xyz * mat3( modelViewMatrix );
    vec2 cAt = vec2( dot( cEye, cN ), dot( cEye, cross( aAlong, cN ) ) ) / max( length( cEye ), 0.0001 );
    cAt /= max( length( cAt ), 0.0001 );
    mvPosition.xyz += ( 1.0 - spOut( cAt, spTurned( cAt ), dot( normalize( cEye ), aAlong ) ) ) * aIn;
  }`);
  };
  mat.customProgramCacheKey = () => 'woody-part' + (soft ? '-soft' + E.join('-') : '-dots')
    + JSON.stringify([HAND_CARD.through, HAND_CARD.room, HAND_CARD.gleam]);
  return mat;
}

// The picture of one part as it is drawn now: {geo, mat, pic, px, key}, or
// null where no picture can be taken (a lost context; a page with none). The
// part is built in full and photographed by the herbs' own picture-taker, the
// plant's leaves being `leafColour` this month. `kind`: the plant's, where
// its model names kinds.
function partPictureKey(model, part, stage, v, leafColour, surf, kind) {
  return [_wpKit(model, part, kind).key, stage, v, surf, leafColour.getHexString(), _hdCardSoft() ? 'soft' : 'dots',
          part.tile || WOODY_PARTS.tile, part.far || 'cross'].join('|');
}
function partPicture(model, part, stage, v, leafColour, surf, kind) {
  const soft = _hdCardSoft(), px = part.tile || WOODY_PARTS.tile, far = part.far || 'cross', kit = _wpKit(model, part, kind);
  const key = partPictureKey(model, part, stage, v, leafColour, surf, kind);
  let c = _WP_SHEETS.get(key);
  if (!c) {
    const whole = handGeometry(kit, stage, v, 2, part.len, part.wid);
    const [R, y0, y1] = _hdCardBounds(whole);
    if (!(R > 0) || !(y1 > y0)) return null;
    const pic = _hdCardPicture(whole, surf, leafColour, _wpViews(R, y0, y1, px, far), 2 * px, px, false, undefined, WOODY_PARTS.aniso);
    if (!pic) return null;
    handGeoSeen(whole);
    c = { geo: _wpCards(R, y0, y1, px, far), mat: _wpPictureMaterial(pic, soft), pic: pic, px: px, key: key, soft: soft,
          mb: 2 * px * px * 4 * (4 / 3) * 1.25 / 1e6 };             // (as a herb's: 15ia-handcards.js)
    _WP_SHEETS.set(key, c);
  }
  return handAsked(c);                              // 15id-handgeo.js
}
// At the end of a build, and of looking ahead: 15id-handgeo.js handGoing. (Until V4.88 it was so many of them, those
// that stood among them, and two months of a park's shrubs were more: each month's were taken again inside its build.)
function woodyPicturesTrim(dear) {
  for (const s of handGoing([..._WP_SHEETS.values()], WOODY_PARTS.sheets, dear)) {
    s.geo.dispose(); s.mat.dispose(); s.pic.map.dispose(); s.pic.faces.dispose(); _WP_SHEETS.delete(s.key);
  }
}

// ── what a branch end is photographed with (V4.64) ──────────────────────────
// A crown's card is the picture of a whole branch end, a dozen shoots at life
// size (22f-spraylook.js), and a part stands on the first of them only. The
// others are photographed with theirs on, as a part's `sit.ends` says (the
// share of a branch end's shoots that carry one): a saskatoon in May with one
// raceme to a card was green, and the twelve it has cost nothing to draw.
//
// A part that is itself a length of twig (`sit.twig`: a willow's, its catkins
// along it) is cut to the shoot's length and runs from its foot to its end: in
// its place ('whole', on bare twigs) or along it ('beside', among its leaves).
// Its builder is told the length as `o.H`.
//
// {key, list: [{model, kind, kit, part, stage, ends, twig, how, back}]}, or null for a plant
// whose branch ends carry nothing this month that they are to be photographed with.
const _wpStage = (part, p, month, kind) => (woodyBears(p) ? part.stage(p, month, kind) : '');      // (none on one just planted: 03d-woody.js)
const WORN_CUTS = [0.4, 0.55, 0.7, 0.85, 1];        // the lengths such a part is cut to, in shares of its own
function woodyWorn(p, month) {
  const model = woodyModelFor(p);
  if (!model) return null;
  const q = Object.create(p), kind = woodyKindOf(p), list = [];
  q.health = 1; q.opacity = 1;                       // one picture for the species: a failing plant's is drawn as its leaves are
  for (const part of model.parts) {
    const sit = part.sit || {}, stage = sit.ends ? _wpStage(part, q, month, kind) : '';
    if (!stage) continue;
    const of = (v, d) => (typeof v === 'function' ? v(stage, kind) : v == null ? d : v), ends = of(sit.ends, 0);
    if (!(ends > 0)) continue;
    const as = part.alike && part.alike.indexOf(stage) >= 0 ? '' : kind;
    list.push({ model: model, kind: as, kit: _wpKit(model, part, as), part: part, stage: stage, ends: ends, twig: of(sit.twig, ''), how: of(sit.how, 'along'), back: of(sit.back, 0) });
  }
  return list.length ? { key: list.map((w) => w.kit.key + ':' + w.stage).join('+'), list: list } : null;
}

// The shoots of those branch ends that may carry one, each end's in the order they are come to.
function _wornShoots(tiles, seed) {
  const rnd = mulberry32(seed + 40503);
  return tiles.map((t) => t.B.ends.map((e, i) => ({ e, twig: t.B.twigs[i], r: rnd(), v: Math.floor(rnd() * 997), s: rnd() })).slice(1).sort((a, b) => a.r - b.r));
}
// How the part `w` stands on the shoot `o` of an end whose way down is `g`: {x, y, z, dx, dy, dz:
// its foot and its way, size, cut: to what share of its length, b: how far back of the foot,
// v: which of its builds}; or null, on a shoot too short to be one.
function _wornOn(w, o, g) {
  const at = o.twig && [0, 1, 2].map((i) => o.e[i] - o.twig.from[i]), long = at ? Math.hypot(at[0], at[1], at[2]) : 0;
  let [x, y, z, dx, dy, dz] = o.e, cut = 1, size = w.part.len * (0.86 + 0.28 * o.s), b = Math.max(0, w.back) * size;
  if (w.twig) {
    cut = WORN_CUTS.reduce((best, c) => (Math.abs(c * w.part.len - long) < Math.abs(best * w.part.len - long) ? c : best));
    if (!at || (w.twig === 'whole' && long < 0.7 * WORN_CUTS[0] * w.part.len)) return null;
    size = cut * w.part.len;
    [x, y, z] = o.twig.from; [dx, dy, dz] = at.map((q) => q / long); b = 0;
  } else if (at) b = Math.min(b, long);
  return { x, y, z, dx, dy, dz, size, cut, b, v: partVariant(w.part, -(dx * g[0] + dy * g[1] + dz * g[2]), o.v) };
}
// The builds that those ends may ask for, so that they can be made first (28gc-aheadwoody.js): [[w, v, cut]].
function woodyWornAsks(worn, tiles, seed) {
  const out = new Map(), shoots = _wornShoots(tiles, seed);
  tiles.forEach((t, i) => { for (const o of shoots[i]) for (const w of worn.list) { const on = _wornOn(w, o, t.g); if (on) out.set([w.kit.key, on.v, on.cut].join('|'), [w, on.v, on.cut]); } });
  return [...out.values()];
}

// Those parts as they stand on the shoots of the branch ends in `tiles` ({B: the
// end as built, g: the way down, box: [left, right, bottom, top] of the picture
// it is in, dx: how far along it was moved}), to be photographed. The first
// shoot is left for the part that stands there itself; a part that would reach
// out of its picture is not put on. Which shoots carry one is one run of chance
// for the species, so the fruit hangs where a flower was. A mesh marked `lent`
// was cut for this picture alone, and its taker is to throw its geometry away.
function woodyWornMeshes(worn, tiles, seed, leafCol, surf) {
  const T = _wpTmp(), byBuild = new Map(), owed = new Map(), corner = new THREE.Vector3(), orders = _wornShoots(tiles, seed);
  tiles.forEach((t, end) => {
    const order = orders[end], shoots = order.length, gone = [];
    for (const w of worn.list) {
      // An end with one side shoot, at less than even odds, had none: what it is owed goes to the next.
      const lone = shoots === 1 && w.ends < 0.5, due = w.ends * shoots + (lone ? owed.get(w) || 0 : 0), want = Math.round(due);
      let left = want;
      while (left > 0 && order.length) {
        const o = order.shift(), g = t.g, on = _wornOn(w, o, g);
        if (!on) continue;
        const { x, y, z, dx, dy, dz, size, cut, b, v } = on;
        if (w.how === 'hang') T.Y.set(g[0], g[1], g[2]); else if (w.how === 'up') T.Y.set(-g[0], -g[1], -g[2]); else T.Y.set(dx, dy, dz);
        T.Y.normalize();
        // As _wpPlace's: along its twig, +z is the sky's side; hanging or standing, it faces out.
        if (w.how === 'along') T.Z.set(-g[0], -g[1], -g[2]); else T.Z.set(0, 0, 1);
        T.Z.addScaledVector(T.Y, -T.Z.dot(T.Y));
        if (T.Z.lengthSq() < 0.003) T.Z.set(1, 0, 0).addScaledVector(T.Y, -T.Y.x);
        T.Z.normalize(); T.X.crossVectors(T.Y, T.Z).normalize();
        const m = new THREE.Matrix4().makeBasis(T.X, T.Y, T.Z);
        // A cluster stands to the light, before most of the leaves about it, some more and some less.
        m.setPosition(x + t.dx - dx * b, y - dy * b, z - dz * b + (w.twig ? 0 : 0.004 + (t.fore || 0) * (0.15 + 0.85 * ((o.v * 0.618) % 1)))); m.scale(T.s.set(size, size, size));
        const key = [w.kit.key, v, cut].join('|');
        let B = byBuild.get(key);
        if (!B) {
          const whole = handGeometry(w.kit, w.stage, v, 2, cut * w.part.len, w.part.wid, cut < 1), [R, y0, y1] = _hdCardBounds(whole);
          byBuild.set(key, B = { whole, R: w.twig ? 0 : 0.7 * R, y0, y1, at: [], lent: cut < 1 });
        }
        const slack = w.twig ? 0.012 : 0.1 * size;
        let inside = true;
        for (const cx of [-B.R, B.R]) for (const cy of [B.y0, B.y1]) for (const cz of [-B.R, B.R]) {
          corner.set(cx, cy, cz).applyMatrix4(m);
          if (corner.x < t.box[0] + t.dx - slack || corner.x > t.box[1] + t.dx + slack || corner.y < t.box[2] - slack || corner.y > t.box[3] + slack) inside = false;
        }
        if (!inside) continue;
        B.at.push(m); left--;
        if (w.twig === 'whole') gone.push(o.twig.idx);
      }
      if (lone) owed.set(w, due - want + left);
    }
    if (gone.length) t.B.wood.idx = t.B.wood.idx.filter((_, i) => !gone.some(([a, b]) => i >= a && i < b));
  });
  const out = [];
  for (const B of byBuild.values()) {
    for (const part of HAND_PARTS) {
      if (!B.whole[part]) continue;
      if (!B.at.length) { if (B.lent) B.whole[part].dispose(); continue; }
      const mesh = new THREE.InstancedMesh(B.whole[part], _hdPhotoMaterial(part, surf), B.at.length);
      B.at.forEach((m, i) => { mesh.setMatrixAt(i, m); mesh.setColorAt(i, part === 'leaf' ? leafCol : T.white); });
      mesh.renderOrder = WOODY_PARTS.order + handOrder(part);
      mesh.userData.lent = B.lent; mesh.userData.worn = part === 'pig' ? B.at.length : 0;
      out.push(mesh);
    }
  }
  return out;
}
// Plants whose branch ends are photographed with different things are drawn apart (03d-woody.js, 04-quality.js).
function woodyWornKey(p, month) { const w = p.drawn ? woodyWorn(p, month) : null; return w ? '_' + w.key : ''; }

// What the parts of `p` are photographed in besides their own colours: the leaves' of this month,
// a plant's in full health; and out of leaf, when what is not flower or fruit on a part is twig, its bark's.
function _wpSheetColour(p, month, bare) {
  if (bare) return new THREE.Color(p.bark_color || '#6b5236');
  const tint = Object.create(p);
  tint.health = 1; tint.opacity = 1;
  return kindColor(tint, month);
}
// Every picture the parts of `p` may be drawn with this month, as partPicture is asked for them
// (28g-ahead.js, for a scene that is not built yet): [[model, part, stage, v, colour, surface, kind]].
function woodyPictures(p, month) {
  const model = woodyModelFor(p), out = [];
  if (!model) return out;
  const surf = leafSurfaceFor(p), col = _wpSheetColour(p, month, woodyYear(p, month).bare), kind = woodyKindOf(p);
  for (const part of model.parts) {
    const stage = _wpStage(part, p, month, kind);
    if (!stage) continue;
    const as = part.alike && part.alike.indexOf(stage) >= 0 ? '' : kind;
    for (let v = 0; v < Math.max(1, part.variants || 1); v++) out.push([model, part, stage, v, col, surf, as]);
  }
  return out;
}

// ── the layer ───────────────────────────────────────────────────────────────
// {group, n and its columns: every part there is (22kb-partlist.js), hosts: [{p, twig, leafCol, pigCol}], made: every bucket,
//  plants: [{x, y, z, r, from, to}], buckets: those that are drawn, shown: Set, want: Map, at: [{it, pool, slot}], d2, true2, last, spent}
let _wp = null;
// What a bucket's parts are drawn by, `n` of them so far, in sheets of numbers that grow with it.
const _WP_SHEET = [['m', 16], ['col', 3], ['aHost', 4], ['aAt', 4], ['aIn', 3], ['aAlong', 3], ['aFace', 3]];
const _wpMany = new Map();               // how many it had last time: the next month's has nearly always as many
function _wpRoom(b) {
  const room = b.room ? b.room * 2 : Math.max(64, _wpMany.get(b.name) || 0);
  const longer = (was, size, kind) => { const a = new kind(room * size); if (was) a.set(was); return a; };
  for (const [name, size] of _WP_SHEET) b[name] = longer(b[name], size, Float32Array);
  b.root = longer(b.root, 4, Float64Array);
  b.room = room;
}

// From buildPlants (04-quality.js), after the bodies and the herbs made by
// hand and before the flowers and the fruit. Returns the plants whose
// flowers, and whose fruit, a model makes: the two general layers leave
// those out. A plant is the model's only where its parts can stand: it has
// a body that says where its twigs are, and a picture can be taken.
function buildWoodyParts(plants, month, year, terrain) { return atOnce(woodyPartsSteps(plants, month, year, terrain)); }
function* woodyPartsSteps(plants, month, year, terrain) {
  _wp = null;
  const made = { flowers: new Set(), fruit: new Set() };
  if (typeof renderer === 'undefined' || !renderer) return made;
  const T = _wpTmp(), by = new Map(), fr = {}, e = T.M.elements, S = partList({ group: plantsGroup, plants: [], buckets: [], shown: new Set(),
                                                                                want: new Map(), at: [], last: -1e9, spent: 0 });
  for (const p of plants || []) {
    const model = woodyModelFor(p);
    if (!model) continue;
    yield;
    const F = partEnds(p, month, WOODY_PARTS.most, model.spread, model.over);
    if (!F || !F.n) continue;
    const surf = leafSurfaceFor(p), sheetCol = _wpSheetColour(p, month, F.bare);
    const leafCol = F.bare ? fadeToward(p.bark_color || '#6b5236', p.opacity) : bodyColor(p, month);
    const plain = fadeColor(witherColor(T.white, p.health), p.opacity), pigCol = F.bare ? plain : ownTone(p, plain);      // (bark is not green: 01d-season.js)
    const larger = F.bare ? 1 : 1 + (F.gain - 1) * WOODY_PARTS.size, rnd = mulberry32(hashPid(p.plant_id) + 7129), tw = F.bare ? null : F.twig;
    const twig = tw && { r: tw.r * F.gain * F.scale, col: fadeColor(witherColor(new THREE.Color(tw.col).lerp(new THREE.Color(tw.old || tw.col), 0.5), p.health), p.opacity) };
    const from = S.n, kind = woodyKindOf(p), at = F.at;                      // one kind a plant, by where it stands
    const who = S.hosts.push({ p: p, twig: twig, leafCol: leafCol, pigCol: pigCol }) - 1;
    let next = 0, ok = true;
    for (const part of model.parts) {
      const stage = _wpStage(part, p, month, kind);
      if (!stage) continue;
      // In a stage the part calls alike it is one thing whatever the plant's kind: one geometry, one sheet of pictures.
      const as = part.alike && part.alike.indexOf(stage) >= 0 ? '' : kind;
      const sit = part.sit || {}, of = (v, d) => (typeof v === 'function' ? v(stage, kind) : v == null ? d : v);
      const n = Math.min(F.n - next, of(sit.most, WOODY_PARTS.most), Math.round(of(sit.share, 1) * F.total));
      const how = of(sit.how, 'along'), back = of(sit.back, 0);
      const turn = indHash(p), own = [];            // its variants, each looked for once
      for (let j = 0; j < n; j++) {
        const o = (next + j) * WP_END, v = partVariant(part, at[o + 4], turn + j);
        let b = own[v];
        if (!b) {
          const kit = _wpKit(model, part, as), key = [kit.key, stage, v, surf, sheetCol.getHexString()].join('|');
          b = by.get(key);
          if (!b) by.set(key, b = { model: model, part: part, as: as, stage: stage, v: v, surf: surf, kit: kit, name: kit.key + '|' + stage + '|' + v, mesh: null, n: 0, room: 0, names: [], ids: [], pool: {}, at: S.made.length,
                                    pic: latePart(model, part, stage, v, sheetCol, surf, as) });      // (28o-late.js: or what is there until it is)
          if (b.at === S.made.length) S.made.push(b);
          own[v] = b;
        }
        if (!b.pic) { ok = false; break; }
        // In leaf as much larger than life as the leaves; out of leaf at its true size.
        const size = part.len * F.scale * larger * (0.86 + 0.28 * rnd());
        if (b.n === b.room) _wpRoom(b);
        fr.x = at[o]; fr.y = at[o + 1]; fr.z = at[o + 2]; fr.dx = at[o + 3]; fr.dy = at[o + 4]; fr.dz = at[o + 5]; fr.len = at[o + 6]; fr.ox = at[o + 7]; fr.oz = at[o + 8];
        const i = b.n++, t = _wpPlace(T.M, fr, how, back, size), a = i * 4, c = i * 3, rooted = !!(twig && at[o + 15]);
        b.m.set(e, i * 16);
        b.col[c] = pigCol.r; b.col[c + 1] = pigCol.g; b.col[c + 2] = pigCol.b;
        b.aHost.set(F.host, a);
        b.aAt[a] = at[o + 9] + at[o + 12] * t; b.aAt[a + 1] = at[o + 10] + at[o + 13] * t; b.aAt[a + 2] = at[o + 11] + at[o + 14] * t; b.aAt[a + 3] = F.wind;
        const lies = at[o + 15] && at[o + 19];
        for (let q = 0; q < 3; q++) {
          b.aIn[c + q] = lies ? at[o + 16 + q] - e[12 + q] : 0; b.aAlong[c + q] = lies ? at[o + 20 + q] : 0; b.aFace[c + q] = lies ? at[o + 23 + q] : 0;
        }
        if (rooted) _wpRoot(b.root, a, e, at[o + 16], at[o + 17], at[o + 18], twig.r, size);
        b.names[i] = p.common_name || ''; b.ids[i] = p.plant_id;
        partPut(S, b, i, who, e[12], e[13], e[14], rooted);
      }
      if (!ok) break;
      next += Math.max(0, n);
    }
    // No picture could be taken of one of its parts: the general layers keep the plant.
    if (!ok) {
      partsCut(S, from);
      continue;
    }
    if (model.makes && model.makes.flowers) made.flowers.add(p);
    if (model.makes && model.makes.fruit) made.fruit.add(p);
    if (S.n > from) {
      // Its crown as a ball, for the step: no part of a plant further off than this is near.
      const h = Math.max(0.2, bodyHeightOf(p)), r = Math.max(h, p.canopy_m || 1) * 0.75 + 0.6;
      S.plants.push({ x: F.host[0], y: F.gy + h / 2, z: F.host[1], r: r, from: from, to: S.n });
    }
  }
  for (const b of by.values()) {
    const n = b.n; yield;
    if (!n || !b.pic) continue;
    _wpMany.set(b.name, n);
    const geo = _hdOwn(b.pic.geo, n, 0);            // 15j-byhand.js: the card's buffers, and this mesh's own `aGone`
    const mesh = new THREE.InstancedMesh(geo, b.pic.mat, 0), own = (name, size) => new THREE.InstancedBufferAttribute(b[name].slice(0, n * size), size);
    mesh.count = n;
    for (const [name, size] of _WP_SHEET) {
      const a = own(name, size);
      if (name === 'm') mesh.instanceMatrix = a; else if (name === 'col') mesh.instanceColor = a; else geo.setAttribute(name, a);
      b[name] = null;                               // (it is the mesh's now)
    }
    b.root = b.root.slice(0, n * 4);
    mesh.castShadow = false;                        // as a flower card casts none: the body's leaves do
    mesh.receiveShadow = true;
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.renderOrder = WOODY_PARTS.order + S.buckets.length * 1e-4;
    mesh.userData.part = 'part_picture';
    mesh.userData.partKey = b.name;
    b.names.length = b.ids.length = n;
    mesh.userData.pick = b.names;                   // a click finds its plant, and the year slider grows it
    mesh.userData.pickId = b.ids;
    b.mesh = mesh; latePartStands(b);
    plantsGroup.add(mesh);
    S.buckets.push(b);
  }
  if (S.n) { partsAll(S); _wp = S; }
  return made;
}

// The parts of one kind, stage and variant drawn as themselves: a pool of
// each of the kit's three bodies, in full (`lod` 2) or lighter (1), filled by
// the step. Each carries where its plant stands and the point it sits on.
function _wpPool(S, b, lod) {
  const g = handGeometry(b.kit, b.stage, b.v, lod, b.part.len, b.part.wid), pool = { used: 0, tris: g.tris, meshes: [] };
  pool.cap = Math.min(b.n, WOODY_PARTS.pool[lod]);
  for (const body of HAND_PARTS) {
    if (!g[body]) continue;
    const geo = _hdOwn(g[body], pool.cap, 0);
    for (const name of ['aHost', 'aAt']) {
      const a = new THREE.InstancedBufferAttribute(new Float32Array(pool.cap * 4), 4);
      a.setUsage(THREE.DynamicDrawUsage);
      geo.setAttribute(name, a);
    }
    const mesh = new THREE.InstancedMesh(geo, handMaterial(body, b.surf, true), pool.cap);
    mesh.castShadow = false;
    mesh.receiveShadow = true;
    mesh.frustumCulled = false;                     // its parts change under it
    mesh.count = 0;
    mesh.renderOrder = WOODY_PARTS.order + 0.1 + handOrder(body);
    mesh.userData.part = 'part_near';
    mesh.userData.partBody = body;
    mesh.userData.partLod = lod;
    S.group.add(mesh);
    pool.meshes.push(mesh);
  }
  return pool;
}
function _wpTris(b, lod) {
  return handGeometry(b.kit, b.stage, b.v, lod, b.part.len, b.part.wid).tris;
}

// The near parts' twigs, all of the scene's in one mesh.
function _wpTwigs(S) {
  const n = Math.min(S.n, WOODY_PARTS.near), geo = _hdOwn(_wpTwigGeo(), n, 0);
  for (const name of ['aHost', 'aAt']) geo.setAttribute(name, new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4));
  const mesh = new THREE.InstancedMesh(geo, handMaterial('pig', '', true), n);
  mesh.castShadow = false; mesh.receiveShadow = true; mesh.frustumCulled = false; mesh.count = 0; mesh.renderOrder = WOODY_PARTS.order + 0.05;
  mesh.userData.part = 'part_twig';
  S.group.add(mesh);
  return { mesh: mesh, cap: n, used: 0 };
}

// From the loop, each frame (08-modes.js, typeof-guarded). Chooses every
// WOODY_PARTS.every ms; between, only copies each part's matrix from the
// picture it stands in for, so a growing or a leaning plant's parts go with
// it (15h-clusters.js's arrangement).
function stepWoodyParts(t, still) {
  const S = _wp;
  if (!S || S.group !== plantsGroup) { _wp = null; return; }
  const T = _wpTmp(), q = Math.max(0, Math.min(2, QUALITY));
  if (t - S.last >= WOODY_PARTS.every) {
    S.last = t;
    const reach = (typeof STYLISED !== 'undefined' && STYLISED) ? 0
      : (WOODY_PARTS.reach || NEAR_BLOOMS.reach)[q];                 // 15h-clusters.js
    partsFar(S);
    const e = camera.position, d2 = S.d2, far = reach * WOODY_PARTS.keep, xyz = S.xyz;
    camera.getWorldDirection(T.F);
    d2.fill(Infinity);
    for (const pl of S.plants) {
      if (Math.hypot(pl.x - e.x, pl.y - e.y, pl.z - e.z) - pl.r > far) continue;
      for (let i = pl.from; i < pl.to; i++) {
        const dx = xyz[3 * i] - e.x, dy = xyz[3 * i + 1] - e.y, dz = xyz[3 * i + 2] - e.z;
        const dd = dx * dx + dy * dy + dz * dz, along = dx * T.F.x + dy * T.F.y + dz * T.F.z;
        S.true2[i] = dd;
        d2[i] = along > 0 && along * along > WOODY_PARTS.cone * dd ? dd : dd * WOODY_PARTS.beside;
      }
    }
    let pick = reach > 0 ? nearChoice(d2, S.shown, reach, WOODY_PARTS.keep, WOODY_PARTS.near) : [];
    if (!still && typeof nearPartsGrown === 'function') pick = nearPartsGrown(S, pick, reach);          // 28m-near.js
    const own = (it) => (it.rooted ? _WP_TWIG.tris : 0);
    const lods = partChoice(pick.map((i) => { const it = partItem(S, i); return { d2: S.true2[i], full: _wpTris(it.b, 2) + own(it), light: _wpTris(it.b, 1) + own(it) }; }),
                            WOODY_PARTS.tris[q], WOODY_PARTS.whole[q]);
    const want = new Map();
    pick.forEach((i, k) => { if (lods[k]) want.set(i, lods[k]); });
    let same = want.size === S.want.size;
    if (same) for (const [i, lod] of want) if (S.want.get(i) !== lod) { same = false; break; }
    if (!same) {
      S.want = want;
      const touched = new Set(), now = new Set();
      const gone = (it, v) => { it.b.mesh.geometry.attributes.aGone.setX(it.i, v); touched.add(it.b.mesh); };
      for (const b of S.buckets) for (const lod of [1, 2]) if (b.pool[lod]) b.pool[lod].used = 0;
      S.at = []; S.spent = 0;
      if (S.twigs) S.twigs.used = 0;
      for (const [i, lod] of want) {
        const it = partItem(S, i), b = it.b, pool = b.pool[lod] || (b.pool[lod] = _wpPool(S, b, lod));
        if (pool.used >= pool.cap) continue;        // more of one kind than a pool holds: it stays its picture
        const slot = pool.used++, from = b.mesh.geometry.attributes;
        for (const mesh of pool.meshes) {
          mesh.setColorAt(slot, mesh.userData.partBody === 'leaf' ? it.as.leafCol : it.as.pigCol);
          for (const name of ['aHost', 'aAt']) {
            const a = mesh.geometry.attributes[name];
            a.setXYZW(slot, from[name].getX(it.i), from[name].getY(it.i), from[name].getZ(it.i), from[name].getW(it.i));
            a.needsUpdate = true;
          }
          if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
        }
        const w = { it: it, pool: pool, slot: slot, twig: null, at: 0 };
        if (it.rooted) {
          const tw = S.twigs || (S.twigs = _wpTwigs(S)), A = tw.mesh.geometry.attributes;
          if (tw.used < tw.cap) {
            w.twig = _wpTwigAt(new THREE.Matrix4(), ...b.root.subarray(it.i * 4, it.i * 4 + 4)); w.at = tw.used++;
            tw.mesh.setColorAt(w.at, it.as.twig.col);
            for (const name of ['aHost', 'aAt']) A[name].setXYZW(w.at, from[name].getX(it.i), from[name].getY(it.i), from[name].getZ(it.i), from[name].getW(it.i));
          }
        }
        S.at.push(w);
        S.spent += pool.tris + own(it);
        now.add(i);
        if (!S.shown.has(i)) gone(it, 1);
      }
      for (const i of S.shown) if (!now.has(i)) gone(partItem(S, i), 0);
      for (const b of S.buckets) {
        for (const lod of [1, 2]) if (b.pool[lod]) for (const mesh of b.pool[lod].meshes) mesh.visible = (mesh.count = b.pool[lod].used) > 0;
      }
      if (S.twigs) {
        const mesh = S.twigs.mesh;
        mesh.visible = (mesh.count = S.twigs.used) > 0;
        for (const a of [mesh.geometry.attributes.aHost, mesh.geometry.attributes.aAt, mesh.instanceColor]) if (a) a.needsUpdate = true;
      }
      for (const mesh of touched) mesh.geometry.attributes.aGone.needsUpdate = true;
      S.shown = now;
    }
  }
  for (const w of S.at) {
    w.it.b.mesh.getMatrixAt(w.it.i, T.M);
    for (const mesh of w.pool.meshes) { mesh.setMatrixAt(w.slot, T.M); mesh.instanceMatrix.needsUpdate = true; }
    if (w.twig) { const mesh = S.twigs.mesh; mesh.setMatrixAt(w.at, T.N.multiplyMatrices(T.M, w.twig)); mesh.instanceMatrix.needsUpdate = true; }
  }
}

// For a still and a probe: choose now, whatever the clock says. Back comes
// what the scene carries: its parts, how many of them are themselves in full
// and lighter and the triangles those spend, and its meshes of pictures.
function woodyPartsNow() {
  if (_wp) { _wp.last = -1e9; stepWoodyParts(performance.now(), true); }
  if (!_wp) return null;
  let full = 0, light = 0;
  for (const w of _wp.at) { if (w.pool.meshes[0] && w.pool.meshes[0].userData.partLod === 2) full++; else light++; }
  return { parts: _wp.n, full: full, light: light, triangles: _wp.spent, meshes: _wp.buckets.length };
}

// For a probe: each sheet's size, the share of it that is covered, and whether the standing scene is drawn with it.
function woodySheetsNow() {
  const out = [];
  for (const c of _WP_SHEETS.values()) {
    const d = handPhotoPixels(c.pic.map);
    let n = 0;
    for (let i = 3; i < d.length; i += 4) n += d[i];
    out.push({ key: c.key, side: c.px, cover: n / 255 / (d.length / 4), soft: !!c.soft, mb: c.mb, stands: handStands(c) });
  }
  return out;
}

// What a scene's rebuild must not free (05-flowers.js disposeDesignGroup):
// the pictures' cards and materials. The parts' own geometry and materials
// are the kit's, and it keeps them (15j-byhand.js handShared).
function woodyPartsShared() {
  const geos = [], mats = [];
  for (const c of _WP_SHEETS.values()) { geos.push(c.geo); mats.push(c.mat); }
  return { geos: geos, mats: mats };
}

if (typeof window !== 'undefined') {
  window.woodyModelFor = woodyModelFor;
  window.woodyKindOf = woodyKindOf;
  window.buildWoodyParts = buildWoodyParts;
  window.stepWoodyParts = stepWoodyParts;
  window.woodyPartsNow = woodyPartsNow;
  window.woodyPartsShared = woodyPartsShared;
  window.woodySheetsNow = woodySheetsNow;
}
if (typeof module !== 'undefined') {
  module.exports = { WOODY_MODELS, WOODY_PARTS, woodyModelFor, woodyPlace, woodyKindOf, woodyYear, partChoice };
}

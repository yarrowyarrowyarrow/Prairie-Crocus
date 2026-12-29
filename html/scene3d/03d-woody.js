// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html — it shares the global scope
// with its siblings (THREE and friends are globals set by the
// bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P5 — see docs/DESIGN_PHILOSOPHY.md
//
// A shrub drawn from its own numbers (V3.49, F268).
//
// The baked shrub figures are eight shapes in a few leaf classes: five to
// eleven stems as thick as an arm with leaf cards at their ends. Read against
// photographs of the region's 34 native shrubs, 23 had the wrong stems, 16
// were far too sparse and 22 had leaves the wrong size. Where somebody has
// read a shrub's leaf and habit and counted its stems (src/shrub_habit.py
// writes a `drawn` block with body 'woody'), this chunk builds the shrub from
// them: as many stems as it sends up, each forking again and again to leafy
// shoots, with its own leaf in its outline and arrangement on them. One body
// is built for a species and placed for each plant of it.
//
// What nothing records, and is derived here as a stated estimate:
//  * how thick a stem is: WOODY_PIPE, from the stem count and the crown the
//    stems share (the same crown on more stems is thinner stems);
//  * where the branches leave and how long they are: each axis carries
//    children enough to end in the shoots the leaves need, inside an outline
//    that follows from the habit (_wdEnvelope);
//  * how many leaves a shoot holds (WOODY_PER_SHOOT).
//
// A grown shrub carries tens of thousands of leaves and no budget draws them
// one by one. So the leaves are drawn a shoot at a time: a flat card the size
// of a leafy shoot, cut to the outline of the twig and its leaves by a mask
// painted here (_wdSpray), in the species' leaf outline and arrangement, the
// way the leaves of a spray lie more or less in one plane. Where the cards the
// budget buys cannot cover the crown (WOODY_COVER) at life size, they are
// drawn larger, up to WOODY_GAIN_MAX: the factor is in
// userData.woody.plan.gain. A dogwood comes out at 1 and a 4 m saskatoon,
// whose leaves are 4 cm, at about 2.

// The forms (src/shrub_habit.py FORMS; tests/test_shrub_habit.py holds them equal).
const WOODY_FORMS = ['clump', 'thicket', 'arching', 'mat'];
// Triangles one shrub may spend, by detail level: [one WOODY_BUDGET_H[0] tall
// or less, one WOODY_BUDGET_H[1] tall or more]. Stylised draws none of these.
// The baked shrub figure was held to 3,600 and a tree's largest to 6,000.
const WOODY_BUDGET = [[0, 0], [2800, 6000], [5000, 10000]];
const WOODY_BUDGET_H = [1, 4];
// How much larger than life a spray may be drawn, and the share of the crown's
// shell the drawn leaves are asked to cover.
const WOODY_GAIN_MAX = 3;
const WOODY_COVER = 0.75;
// A woody groundcover (creeping juniper, V3.67b) is all leaf from above: its budget grows with
// its ground, to this many times, and its tiny shoots drawn this much larger; V3.67c: its
// branchlets run every way, level (_WD_GROUND_BIAS), leafy to the root, lit from above. Estimates.
const WOODY_GROUND_BUDGET = 3, WOODY_GROUND_GAIN = 2, _WD_GROUND_BIAS = [0.06, 0];
const WOODY_STEMS_MAX = 36;
// A shrub or a tree part grown is built as a smaller one, not as a grown one
// shrunk: at the first of these shares of its grown height that holds it, with
// fewer stems, and its leaves at their own size. Scaled down from the grown
// body a second-summer saskatoon had leaves a centimetre long.
const WOODY_TIERS = [0.4, 0.7, 1];
// And below the first of them at the first of these heights, in metres (V4.99,
// F407). A tree goes in as a whip of 1.2 m or a seedling of half a metre
// (src/woody_growth.py): out of the body of one ten metres tall it was that
// tree in miniature, crown and all, with leaves of six millimetres.
const WOODY_YOUNG_H = [0.5, 0.8, 1.25, 2, 3.2, 5, 8];
function _woodyTier(d) {
  const f = d.mature_h > 0 ? d.height_m / d.mature_h : 1;
  for (const s of WOODY_YOUNG_H) if (s <= 0.8 * WOODY_TIERS[0] * d.mature_h && d.height_m <= s * 1.05) return s / d.mature_h;
  for (const t of WOODY_TIERS) if (f <= t * 1.05) return t;
  return 1;
}
// How broad for its height a part-grown one is beside a grown one of its kind,
// to the nearest of three steps to a doubling: a young spruce is twice as broad.
// Its body is built so; stretched to it, its needles were as well.
function _woodyBroad(d) {
  const r = d.canopy_m > 0 && d.height_m > 0 && d.mature_w > 0 ? d.canopy_m / d.height_m * d.mature_h / d.mature_w : 1;
  return _woodyTier(d) < 1 ? Math.pow(2, Math.round(3 * Math.log2(r)) / 3) : 1;
}
// Whether one is old enough to flower or fruit: a shrub not while it is what it
// was in its pot (a low one flowers there), a tree not under a fifth of its
// grown height. Estimates; a kind may ask for more (22t-cones.js, 22x-catkins.js).
const WOODY_BEARS = { shrub: 0.31, tree: 0.2 };
const woodyBears = (p) => !(p.drawn && p.drawn.mature_h && p.height_m < (WOODY_BEARS[p.plant_type] || 0) * p.drawn.mature_h);
// What a body is built at, for its name in the store.
const woodySizeKey = (d) => _woodyTier(d).toFixed(4) + 'x' + _woodyBroad(d).toFixed(2);
// Sprays one drawn shoot carries.
const WOODY_PER_SHOOT = 3;
// A stem's radius at the ground, in metres: WOODY_PIPE x sqrt(R x H / stems).
// 25 dogwood wands on a 3 m crown come out 1.6 cm thick and a hawthorn's four
// trunks 6 cm, which is what the photographs show; nothing records either.
const WOODY_PIPE = 0.019;
// How far out the stems stand at the ground, as a share of the crown's radius.
const _WD_BASE = { clump: 0.3, thicket: 0.82, arching: 0.25, mat: 0.1 };
// Which way a branch turns from its parent: toward the sky and away from the
// shrub's middle, by form.
const _WD_BIAS = { clump: [0.25, 0.3], thicket: [0.4, 0.05], arching: [0.6, 0.2],
                   mat: [1.0, 0.1] };

const _wdClamp = (x, lo, hi) => Math.max(lo, Math.min(hi, x));

// The crown's radius at `t` of its height, 0 to 1 of its widest, by form: a
// clump is a vase, widest above the middle; a thicket stands straight-sided; an
// arching shrub is a fountain; a mat is widest on the ground.
function _wdEnvelope(form, t) {
  const dome = (t0) => Math.sqrt(Math.max(0, 1 - Math.pow((t - t0) / (1 - t0), 2)));
  if (form === 'mat') return Math.sqrt(Math.max(0, 1 - t * t));
  if (form === 'thicket') return t < 0.7 ? 1 : dome(0.7);
  const t0 = form === 'arching' ? 0.6 : 0.55, low = form === 'arching' ? 0.5 : 0.3;
  return t < t0 ? low + (1 - low) * Math.pow(t / t0, 0.7) : dome(t0);
}

// A shrub's crown as read off its photographs (V3.63, src/shrub_habit.py
// CROWNS; a test holds the two equal). The form says how the stems grow; the
// crown is the outline from across a yard, which until V3.63 was one vase for
// twenty of the 34 native shrubs. `clear` is the share of the height that is
// bare stem below the lowest leafy branch (a chokecherry's, a hawthorn's).
const WOODY_CROWNS = ['vase', 'rounded', 'mound', 'spreading', 'upright', 'irregular', 'mat'];
function _wdCrownEnvelope(crown, t, clear) {
  if (t < clear * 0.98) return 0;
  const u = clear > 0 ? Math.min(1, (t - clear) / Math.max(0.05, 1 - clear)) : t;
  const dome = (u0) => Math.sqrt(Math.max(0, 1 - Math.pow((u - u0) / (1 - u0), 2)));
  switch (crown) {
    case 'vase':                       // narrow at the foot, widest high up
      return u < 0.72 ? 0.22 + 0.78 * Math.pow(u / 0.72, 0.85) : dome(0.72);
    case 'rounded': {                  // a ball sitting on a short foot
      const s = Math.sqrt(Math.max(0, 1 - Math.pow(2 * u - 1, 2)));
      return u < 0.5 ? Math.max(0.42, s) : s;
    }
    case 'mound':                      // widest on the ground, low and domed
      return Math.sqrt(Math.max(0, 1 - Math.pow(u, 1.7)));
    case 'spreading':                  // broad, arching out from a narrower base
      return u < 0.55 ? 0.5 + 0.5 * Math.pow(u / 0.55, 0.6) : dome(0.55);
    case 'upright':                    // straight-sided, flat-topped
      return u < 0.82 ? 0.72 + 0.28 * Math.pow(u / 0.82, 0.4) : dome(0.82);
    case 'irregular':                  // open, with lobes and gaps
      return Math.max(0.15, Math.pow(Math.sin(Math.PI * Math.min(1, u * 0.9 + 0.06)), 0.55)
        * (0.86 + 0.14 * Math.sin(u * 17.0)));
    case 'mat': return Math.sqrt(Math.max(0, 1 - u * u));
    default: return 1;
  }
}
// Which way a branch turns, by crown: [toward the sky, away from the middle].
const _WD_CROWN_BIAS = { vase: [0.45, 0.25], rounded: [0.25, 0.3], mound: [0.1, 0.4],
                         spreading: [0.12, 0.5], upright: [0.55, 0.05],
                         irregular: [0.2, 0.35], mat: [0.05, 0.5] };
// Where a clump's stems end, by crown: [how far out, as a share of the
// radius; how much lower the outermost end than the middle one].
const _WD_CROWN_STEM = { vase: [0.85, 0.35], rounded: [0.7, 0.4], mound: [0.85, 0.62],
                         spreading: [0.95, 0.5], upright: [0.42, 0.15],
                         irregular: [0.85, 0.5], mat: [0.95, 0.8] };

// ── a leafy shoot's outline ─────────────────────────────────────────────────

// Leaves a spray holds, by how narrow the leaf is: a willow shoot the length
// of three or four of its leaves carries far more of them than a dogwood's.
function _wdSprayLeaves(shape) {
  if (shape === 'needle' || shape === 'awl' || shape === 'scale') return 64;
  if (isCompoundShape(shape) || shape === 'palmately_lobed' || shape === 'lobed') return 7;
  const r = LEAF_WIDTH_RATIO[shape] == null ? 0.4 : LEAF_WIDTH_RATIO[shape];
  return r < 0.1 ? 28 : (r < 0.3 ? 16 : (r > 0.8 ? 6 : 9));
}

// ── a card's relief (V4.34, F359) ───────────────────────────────────────────
// A leafy shoot's card was its leaves' outline in one flat green: every leaf
// on it the same, and where two overlapped, one shape. Beside the mask a
// second canvas is painted, leaf for leaf with the same strokes: each leaf in
// a tone of its own (so two that overlap are two), one half of it a shade
// deeper than the other (its fold), a paler midrib and, on a broad leaf, its
// side veins. The material multiplies it into the leaf's colour (`cut.shade`,
// 01b-surface.js plantMaterial). Grey levels of 255: CARD_NEUTRAL is "as the
// colour is", and the material is lifted by its inverse so a card's mean
// brightness is what it was.
const CARD_NEUTRAL = 200;
const _wdGrey = (v) => { const k = Math.max(0, Math.min(255, Math.round(v))); return 'rgb(' + k + ',' + k + ',' + k + ')'; };

// One leaf of `len` pixels, pointing up the canvas from (0, 0): white on the
// mask `g`, and its relief on `g._shade` where the caller gave one.
function _wdPaintLeaf(g, shape, len) {
  _wdLeafShape(g, shape, len);
  const S = g._shade;
  if (!S) return;
  S.setTransform(g.getTransform());
  S._n = (S._n || 0) + 1;
  S._tone = 164 + ((S._n * 37) % 5) * 14;          // five tones, 164 to 220
  S.lineWidth = g.lineWidth; S.lineCap = 'round';
  S.fillStyle = S.strokeStyle = _wdGrey(S._tone);
  _wdLeafShape(S, shape, len);
}

function _wdLeafShape(g, shape, len) {
  if (shape === 'ternate' && window.paintTernate) return paintTernate(g, len);   // 03h-leafyforms.js
  const sh = g._tone;                             // set: this is the relief, not the mask
  const ell = (l, w, y0) => {
    g.beginPath(); g.ellipse(0, -(y0 + l / 2), w / 2, l / 2, 0, 0, 6.2832); g.fill();
    if (!sh) return;
    g.save();                                     // a leaflet's deeper half, and its midrib
    g.beginPath(); g.ellipse(0, -(y0 + l / 2), w / 2, l / 2, 0, -Math.PI / 2, Math.PI / 2); g.closePath();
    g.fillStyle = 'rgba(0,0,0,0.15)'; g.fill();
    g.strokeStyle = _wdGrey(sh + 36); g.lineWidth = Math.max(0.8, w * 0.09);
    g.beginPath(); g.moveTo(0, -y0); g.lineTo(0, -(y0 + l * 0.9)); g.stroke();
    g.restore();
  };
  const stalk = (l) => { g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -l); g.stroke(); };
  const at = (y, a, f) => { g.save(); g.translate(0, -y); g.rotate(a); f(); g.restore(); };
  switch (shape) {
    case 'compound_pinnate': case 'bipinnate': case 'pinnatifid':
      stalk(len * 0.9);
      for (const f of [0.26, 0.48, 0.7])
        for (const a of [1.05, -1.05]) at(len * f, a, () => ell(len * 0.34, len * 0.16, 0));
      at(len * 0.82, 0, () => ell(len * 0.34, len * 0.16, 0));
      return;
    case 'trifoliate': case 'ternate':
      stalk(len * 0.36);
      for (const a of [0, 1.1, -1.1]) at(len * 0.36, a, () => ell(len * 0.62, len * 0.4, 0));
      return;
    case 'compound_palmate':
      stalk(len * 0.36);
      for (const a of [0, 0.6, -0.6, 1.2, -1.2]) at(len * 0.36, a, () => ell(len * 0.62, len * 0.15, 0));
      return;
    case 'palmately_lobed': case 'lobed': {       // a maple's: pointed lobes fanned from the stalk
      stalk(len * 0.25);
      const c = len * 0.48, lobes = [[0, 0.52], [0.85, 0.44], [-0.85, 0.44], [1.75, 0.3], [-1.75, 0.3]];
      g.beginPath();
      for (let i = 0; i <= 40; i++) {
        const a = -2.2 + 4.4 * i / 40;
        let r = 0.2;
        for (const [la, lr] of lobes) r = Math.max(r, lr * Math.pow(Math.max(0, Math.cos((a - la) * 1.7)), 1.5));
        g.lineTo(Math.sin(a) * r * len, -c - Math.cos(a) * r * len);
      }
      g.fill();
      return;
    }
    case 'orbicular': case 'cordate': case 'reniform':
      stalk(len * 0.2);
      ell(len * 0.8, len * 0.8 * (LEAF_WIDTH_RATIO[shape] || 0.9), len * 0.2);
      return;
  }
  // A simple leaf: two curves from the stalk to the tip, widest at its peak.
  const w = len * (LEAF_WIDTH_RATIO[shape] == null ? 0.4 : LEAF_WIDTH_RATIO[shape]) / 2;
  const pk = _PEAK_T[shape] || 0.4, k = 4 / 3;
  g.beginPath(); g.moveTo(0, 0);
  g.bezierCurveTo(w * k, -len * pk * 0.6, w * k, -len * (pk + (1 - pk) * 0.5), 0, -len);
  g.bezierCurveTo(-w * k, -len * (pk + (1 - pk) * 0.5), -w * k, -len * pk * 0.6, 0, 0);
  g.fill();
  if (!sh) return;
  g.save();
  g.beginPath(); g.moveTo(0, 0);                  // one half a shade deeper: the fold
  g.bezierCurveTo(w * k, -len * pk * 0.6, w * k, -len * (pk + (1 - pk) * 0.5), 0, -len);
  g.closePath();
  g.fillStyle = 'rgba(0,0,0,0.15)'; g.fill();
  g.globalCompositeOperation = 'source-atop';     // on a leaf, never beside one
  if (!(typeof LEAF_PARALLEL !== 'undefined' && LEAF_PARALLEL[shape])) {
    g.strokeStyle = _wdGrey(sh + 20); g.lineWidth = Math.max(0.6, len * 0.014);
    for (let i = 1; i <= 5; i++) {
      for (const s of [-1, 1]) {
        g.beginPath(); g.moveTo(0, -len * i / 6.2); g.lineTo(s * w * 1.3, -len * (i / 6.2 + 0.2)); g.stroke();
      }
    }
  }
  g.strokeStyle = _wdGrey(sh + 42); g.lineWidth = Math.max(0.9, len * 0.024);
  g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -len * 0.95); g.stroke();
  g.restore();
}

// A smaller copy of a mask whose share of pixels over the cut is the same as
// the full one's: without it the leaves thin out and vanish with distance,
// their averaged pixels falling under the cut.
function _wdMip(src, w, h, cover) {
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  const g = cv.getContext('2d', { willReadFrequently: true });
  g.imageSmoothingQuality = 'high';
  g.drawImage(src, 0, 0, w, h);
  const im = g.getImageData(0, 0, w, h), px = im.data, v = [];
  for (let i = 0; i < px.length; i += 4) v.push(px[i]);
  v.sort((a, b) => a - b);
  const at = v[Math.min(v.length - 1, Math.floor(v.length * (1 - cover)))];
  const f = Math.min(8, (WOODY_CUT * 255 + 1) / Math.max(1, at));
  for (let i = 0; i < px.length; i += 4) px[i] = px[i + 1] = px[i + 2] = Math.min(255, px[i] * f);
  g.putImageData(im, 0, 0);
  return cv;
}

// The mask for a shoot of `shape` leaves, `perNode` to a node: a twig up the
// middle of the card with its leaves either side. {key, map, depth, cover, w, h}:
// `cover` is the share of the card the leaves fill, and `w` x `h` its size in
// leaf lengths. One a shape and arrangement, kept for the session.
//
// Two layouts. Narrow leaves, needles and leaves in pairs stand along a length
// of shoot, as a willow wand's or a dogwood twig's do. Broad leaves borne
// singly are a short shoot of a few, each on its stalk and no two alike in
// size or angle: nine in two even rows read as one feather-shaped leaf, and
// crowded round a point they ran together into one lobed one.
//
// Leaves in pairs turn a quarter at each node (V3.65), as a dogwood's, a
// honeysuckle's or a cranberry's do: every other pair faces the eye and is
// drawn short, close in to the shoot. Drawn all flat, two even rows of pairs
// read as one pinnate leaf, and a dogwood could not be told from the peavine
// climbing it.
const WOODY_CUT = 0.4;
const _WD_SPRAYS = new Map();
function _wdSpray(shape, perNode) {
  const needle = shape === 'needle' || shape === 'awl' || shape === 'scale';
  const per = needle ? 2 : Math.min(2, perNode);
  const ratio = LEAF_WIDTH_RATIO[shape] == null ? 0.4 : LEAF_WIDTH_RATIO[shape];
  // Narrow but not grass-like leaves borne singly (a cherry's, a meadowsweet's)
  // cluster too: sixteen in two rows read as one feather-shaped leaf (V3.50).
  const cluster = !needle && per === 1 && (ratio >= 0.15 || isCompoundShape(shape));
  const key = (needle ? 'needle' : shape) + '|' + per;
  let sp = _WD_SPRAYS.get(key);
  if (sp) return sp;
  const W = 128, H = cluster ? 192 : 256, cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  const g = cv.getContext('2d', { willReadFrequently: true });
  g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
  g.fillStyle = g.strokeStyle = '#fff'; g.lineCap = 'round';
  // The leaves' relief, painted beside the mask (V4.34); needles have none.
  const relief = needle ? null : document.createElement('canvas');
  if (relief) { relief.width = W; relief.height = H; g._shade = relief.getContext('2d'); }
  const rnd = _lcg(11 + key.length * 97 + key.charCodeAt(0) * 13);      // 01b-surface.js
  const wide = needle ? 2.2 : (cluster ? 2.0 : 1.8), len = W / wide;    // one leaf, in pixels
  const K = cluster ? 6 : _wdSprayLeaves(shape), nodes = Math.max(2, Math.ceil(K / per));
  // Where the shoot's first and last leaves leave it, up the card.
  const y0 = cluster ? len * 0.12 : 3, y1 = H - len * (needle ? 0.7 : (cluster ? 1.08 : 0.9));
  g.lineWidth = 2.6;
  g.beginPath(); g.moveTo(W / 2, H); g.lineTo(W / 2, H - y1); g.stroke();
  g.lineWidth = needle ? 3 : 1.8;
  for (let j = 0; j < nodes; j++) {
    const t = j / (nodes - 1), y = y0 + (y1 - y0) * t, last = j === nodes - 1;
    for (let m = 0; m < per; m++) {
      const side = per > 1 ? (m ? 1 : -1) : (j % 2 ? 1 : -1);
      // How far a leaf stands off the shoot; the last one continues it.
      const facing = !needle && per === 2 && j % 2 === 1;          // decussate (V3.65)
      const off = cluster ? 1.15 - 0.45 * t + (rnd() - 0.5) * 0.35
        : (facing ? 0.22 + rnd() * 0.16 : 0.75 + rnd() * 0.3);
      const a = last && per === 1 ? (rnd() - 0.5) * 0.3 : side * off;
      g.save();
      g.translate(W / 2, H - y); g.rotate(a);
      if (needle) { g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -len * (0.75 + 0.25 * rnd())); g.stroke(); }
      else if (cluster) {                              // on its stalk, clear of the next
        const st = len * 0.1;
        g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -st); g.stroke();
        g.translate(0, -st);
        _wdPaintLeaf(g, shape, len * (0.62 + 0.3 * rnd()));
      } else _wdPaintLeaf(g, shape, len * (0.8 + 0.22 * rnd()) * (facing ? 0.75 : 1));
      g.restore();
    }
  }
  // A pair facing the eye is drawn short but is as much leaf as any other:
  // `leafCover` is the share of the card its leaves would fill laid flat, which
  // is what decides how many cards a crown needs (`cover`, what is painted,
  // keeps the smaller copies honest).
  const facingPairs = !needle && per === 2 ? Math.floor(nodes / 2) : 0;
  const painted = (nodes - facingPairs + facingPairs * 0.5625) / nodes;
  const mk = woodyMask(key, cv, relief);
  sp = Object.assign(mk, { w: wide, h: H / len, leaves: K, cluster,
                           leafCover: Math.min(1, mk.cover / painted) });
  _WD_SPRAYS.set(key, sp);
  return sp;
}

// A painted mask as the material reads it: its smaller copies made here so
// each keeps its share of pixels over the cut (_wdMip), and a depth material
// so the shadow is of what is painted. Shared with 03e-crowns.js's needles.
// `relief`: a canvas of the same size painted beside it, or none.
// Its share of the card is known at once, which every crown is planned by; what
// it is drawn with is made when something is: most crowns wear a leafy branch
// end's picture (22f-spraylook.js), and never ask (V4.86).
function woodyMask(key, cv, relief) {
  const W = cv.width, H = cv.height;
  const px = cv.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, W, H).data;
  let on = 0;
  for (let i = 0; i < px.length; i += 4) if (px[i] > 127) on++;
  const cover = Math.max(0.02, on / (W * H));
  let map = null, depth = null, shade;
  const drawn = () => {
    const mips = [cv];
    for (let w = W >> 1, h = H >> 1; ; w = Math.max(1, w >> 1), h = Math.max(1, h >> 1)) {
      mips.push(_wdMip(cv, w, h, cover));
      if (w === 1 && h === 1) break;
    }
    map = new THREE.CanvasTexture(cv);
    map.mipmaps = mips; map.generateMipmaps = false;
    map.minFilter = THREE.LinearMipmapLinearFilter;
    map.needsUpdate = true;
    return map;
  };
  return { key: 'cut:' + key, canvas: cv, test: WOODY_CUT, cover,
           get map() { return map || drawn(); },
           // The shadow of a card is the shadow of its leaves.
           get depth() { return depth || (depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, alphaMap: map || drawn(), alphaTest: WOODY_CUT })); },
           get shade() { return shade === undefined ? (shade = cardShade(relief)) : shade; } };
}

// A relief canvas as the texture a material multiplies in: over CARD_NEUTRAL
// where nothing was painted, so the mask's soft edge takes no dark fringe.
function cardShade(relief) {
  if (!relief) return null;
  const cv = document.createElement('canvas');
  cv.width = relief.width; cv.height = relief.height;
  const g = cv.getContext('2d');
  g.fillStyle = _wdGrey(CARD_NEUTRAL); g.fillRect(0, 0, cv.width, cv.height);
  g.drawImage(relief, 0, 0);
  const t = new THREE.CanvasTexture(cv);           // values, not colours: read as they are
  t.anisotropy = 4;
  return t;
}

// ── the plan: what the budget buys ──────────────────────────────────────────
const _wdPerNode = (d) => (d.arrangement === 'opposite' ? 2 : d.arrangement === 'whorled' ? 3 : 1);
function woodySpray(d) { return _wdSpray(d.leaf_shape, _wdPerNode(d)); }
function _woodyPlan(d, quality, p) {
  const tier = _woodyTier(d), young = _wdClamp(1 - tier / WOODY_TIERS[0], 0, 1);      // (1: just planted. 0: from four tenths of its height on)
  // How far a shrub has come from its pot to what its photographs show, which are of old ones: bare legs and thick stems come with it (V5.19;
  // a tree's plan has its own, 03e-crowns.js).
  const aged = _wdClamp((tier - WOODY_TIERS[0]) / (1 - WOODY_TIERS[0]), 0, 1);
  const H = Math.max(0.15, d.mature_h * tier), R = Math.max(0.1, d.mature_w / 2 * tier * _woodyBroad(d));
  const L = Math.max(0.004, d.leaf_m), shape = d.leaf_shape;
  const q = _wdClamp(quality, 1, 2), b = WOODY_BUDGET[q];
  const budget = Math.round(b[0] + (b[1] - b[0])
    * _wdClamp((H - WOODY_BUDGET_H[0]) / (WOODY_BUDGET_H[1] - WOODY_BUDGET_H[0]), 0, 1));
  const spray = woodySpray(d);
  // The shell the leaves a person sees stand in: a dome's side and its top.
  const area = d.form === 'mat' ? Math.PI * R * R * 1.3 : Math.PI * R * (R + 2 * H) * 0.7;
  // Sprays that cover it at life size: each fills `cover` of its card, and is
  // seen at an angle.
  const need = WOODY_COVER * area / (spray.w * L * spray.h * L * spray.leafCover * 0.6);
  const crown = WOODY_CROWNS.indexOf(d.crown) >= 0 ? d.crown : '';
  const more = d.ground ? _wdClamp(area / 1.5, 1, WOODY_GROUND_BUDGET) : 1;
  const P = { H, R, L, shape, form: d.form, budget: Math.round(budget * more), area, need, spray,
              gain: 1, cards: 0, tier, gainMax: WOODY_GAIN_MAX * (d.ground ? WOODY_GROUND_GAIN : 1), ground: !!d.ground,
              crown, clear: crown ? _wdClamp((d.clear || 0) * (0.3 + 0.7 * aged), 0, 0.6) : 0,
              // A young shrub has sent up fewer of its stems, and out of a pot it has a few, thinly leaved.
              stems: _wdClamp(Math.round((d.stems || 1) * (0.4 + 0.6 * tier) * Math.pow(1 - young, 0.7)), Math.min(2, d.stems || 1), WOODY_STEMS_MAX),
              young, aged, thin: 1 - 0.4 * young };
  const row = p && window.woodySpraysCan && woodySpraysCan() ? sprigRowFor(p) : null;
  if (row && row.low) {                                             // a juniper: 22g-conifers.js
    Object.assign(P, { low: row.low, flat: row.low.flat, faceUp: row.low.up, needles: true, open: row.open });
    if (!P.ground) P.area = Math.PI * R * (R + 2 * H) * 0.7;
  }
  _woodyBranchEnds(P, p, P.budget * 0.62);
  P.shoots = Math.max(P.stems, Math.round(P.cards / WOODY_PER_SHOOT));
  return P;
}

// The same with what is on a card chosen by how many there are to be: a leafy
// branch end built at life size, as large as the cards need (22d-woodysprays.js,
// V4.64). Where that makes none (needles; a leaf nobody has given) the
// painted spray stays, enlarged until the crown is covered.
function _woodyBranchEnds(P, p, tris) {
  const n = Math.max(1, Math.floor(tris / 2));
  const hb = p && !P.needles && window.woodyHabitFor && woodyHabitFor(p);
  // (A pine's crown is open, 03e-crowns.js; a birch's, 22h-habit.js; and one just planted has few leaves.)
  const area = P.area * (p && P.needles ? P.open || 1 : hb && hb.open || 1) * (P.thin || 1);
  P.sprig = p && typeof woodySprigFor === 'function' ? woodySprigFor(p, area, n) : null;
  if (P.sprig) P.need = SPRIG.cover * area / (P.sprig.leaf * SPRIG.seen);
  _woodyCards(P, tris);
}

// The sprays `tris` triangles buy, and how much larger than life they must be.
function _woodyCards(P, tris) {
  const n = Math.max(1, Math.floor(tris / 2));
  P.gain = _wdClamp(Math.sqrt(P.need / n), 1, P.gainMax || WOODY_GAIN_MAX);
  P.cards = Math.min(n, Math.ceil(P.need / (P.gain * P.gain)));
}

// ── the skeleton ────────────────────────────────────────────────────────────

// One axis from `o` along `dir`, `len` long and `r` thick, that must end in
// `quota` leafy shoots: it carries the children that makes, and its own outer
// part is a shoot. G gathers the stems' geometry and the shoots.
function _wdAxis(G, o, dir, len, r, quota) {
  const P = G.P, rng = G.rng, end = _lbAdd(o, dir, len);
  const shade = 0.55 + 0.4 * _wdClamp(end[1] / P.H, 0, 1);
  // (It thins to its tip, a little thicker than the last twig it carries: at
  // three fifths of its foot, until V4.63, it ended in the air like a cut pipe.)
  if (r >= G.tube) _lbTube(G.S, [o, end], r, r * 0.3, shade);
  else woodStrip(G.S, o, end, r, r * 0.15, shade);                // 02f-bark.js
  if (G.canes) G.canes.push({ a: o, b: end, ra: r, rb: r * 0.3 });      // for its prickles (22e-woodybark.js)
  const kids = quota > 1.5 ? _wdClamp(Math.round(Math.sqrt(quota * 1.5)), 2, 7) : 0;
  G.shoots.push({ a: _lbAdd(o, dir, len * (kids ? 0.5 : 0.12)), b: end });
  const turn = rng() * 6.283;
  for (let j = 0; j < kids; j++) {
    // Shorter and thinner toward the parent's tip.
    const f = 0.22 + 0.64 * (j + 0.3 + 0.4 * rng()) / kids;
    _wdChild(G, _lbAdd(o, dir, len * f), dir, len * (0.62 - 0.26 * f) * (0.8 + 0.4 * rng()),
             r * (1 - 0.45 * f) * 0.55, (quota - 1) / kids, turn + j * 2.39996);
  }
}

// A child axis leaving its parent at `p`, where the parent runs along `tg`:
// out at `psi` round it, turned toward the sky and away from the shrub's
// middle as its form says, and never out of the crown's outline.
function _wdChild(G, p, tg, len, r, quota, psi) {
  // A tree (03e-crowns.js) passes its own outline, bias and droop on G.
  const P = G.P, rng = G.rng, bias = G.bias || (P.ground ? _WD_GROUND_BIAS : _WD_BIAS[P.form]);
  const env = G.env || ((t) => _wdEnvelope(P.form, t));
  const u = _lbUnit(_lbCross(tg, Math.abs(tg[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), w = _lbCross(tg, u);
  const a = psi + rng() * 0.6, th = 0.55 + rng() * 0.4;
  const e = _lbMix(u, w, Math.cos(a), Math.sin(a)), out = _lbUnit([p[0], 0, p[2]]);
  let c = _lbMix(tg, e, Math.cos(th), Math.sin(th));
  if (P.form === 'mat') c = P.ground ? [c[0], Math.abs(c[1]) * 0.1, c[2]] : [c[0] * 0.5, Math.abs(c[1]) * 0.5, c[2] * 0.5];
  c = [c[0] + out[0] * bias[1], c[1] + bias[0], c[2] + out[2] * bias[1]];
  if (c[1] < -(G.droop || 0)) c[1] = -(G.droop || 0) + (-(G.droop || 0) - c[1]) * 0.3;
  c = _lbUnit(c);
  let l = len;
  for (let k = 0; k < 5; k++) {
    const q = _lbAdd(p, c, l);
    if (q[1] <= P.H * 1.02 && _lbLen2(q[0], q[2])
        <= P.R * env(_wdClamp(q[1] / P.H, 0, 1)) + 0.02) break;
    l *= 0.78;
  }
  _wdAxis(G, p, c, l, Math.max(0.0012, r), quota);
}

// The stems from the ground, by form, each with its branches.
function _woodyStems(G) {
  if (G.P.low) return _wdLow(G);                                    // 22g-conifers.js
  const P = G.P, rng = G.rng, { H, R } = P, N = P.stems;
  const r0 = _wdClamp(WOODY_PIPE * Math.sqrt(R * H / N), 0.0015, 0.07);
  const rb = Math.min(R * _WD_BASE[P.form], P.form === 'clump' ? 0.05 * Math.sqrt(N * H) : R)
    * (P.clear > 0.12 ? 0.5 : 1);
  const rot = rng() * 6.283, quota = P.shoots / N;
  const kids = _wdClamp(Math.round(Math.sqrt(quota * 1.5)), 2, 9);
  // A branch off a stem: longer where fewer stems share the crown.
  const reach = _wdClamp(0.9 * R / Math.sqrt(N) + 0.12 * H, 0.08 * H, 0.5 * Math.max(R, H))
    * (P.form === 'thicket' ? 0.55 : 1);
  for (let i = 0; i < N; i++) {
    // Where it stands, 0 at the middle to 1 at the edge: of a few, one is in the middle.
    const fr = Math.sqrt((i + (N < 8 ? 0 : 0.5)) / N), a = rot + i * 2.39996;
    const dx = Math.cos(a), dz = Math.sin(a), jit = 0.85 + 0.15 * rng();
    const base = [dx * rb * fr, 0, dz * rb * fr];
    // `clear`: how far up a stem its first branch leaves. A shrub in leaf is
    // leafy nearly to the ground.
    let at, clear = 0.15;
    if (P.form === 'thicket') {                   // upright, the outer ones shorter
      const h = H * (1 - 0.4 * fr * fr) * jit, lean = h * (0.03 + 0.08 * fr);
      at = (t) => [base[0] + dx * lean * t * t, h * t, base[2] + dz * lean * t * t];
      clear = 0.12;
    } else if (P.form === 'arching' || P.form === 'mat') {   // up and over, or along the ground
      const mat = P.form === 'mat', far = R * (mat ? 0.45 + 0.5 * fr : 0.45 + 0.5 * fr);
      const p1 = [dx * far * (mat ? 0.55 : 0.4), H * (mat ? 0.1 : 1.75) * jit, dz * far * (mat ? 0.55 : 0.4)];
      const p2 = [dx * far, H * (mat ? 0.12 : 0.28) * jit, dz * far];
      at = (t) => {
        const s = 1 - t;
        return [s * s * base[0] + 2 * s * t * p1[0] + t * t * p2[0],
                2 * s * t * p1[1] + t * t * p2[1],
                s * s * base[2] + 2 * s * t * p1[2] + t * t * p2[2]];
      };
      clear = 0.08;
    } else {                                      // a vase: the outer stems lean out
      // A crown that was read says how far out and how low the outer stems end.
      const cs = _WD_CROWN_STEM[P.crown] || [0.8, 0.42];
      const tipR = R * cs[0] * Math.pow(fr, 0.8), tipY = H * (0.97 - cs[1] * Math.pow(fr, 1.5)) * jit;
      at = (t) => [base[0] + (dx * tipR - base[0]) * Math.pow(t, 1.7), tipY * t,
                   base[2] + (dz * tipR - base[2]) * Math.pow(t, 1.7)];
    }
    // Bare below the lowest leafy branch where the crown says so (V3.63).
    // `clear` is a share of the HEIGHT; a leaning stem reaches it further along.
    if (P.clear > 0) {
      const share = P.clear * H / Math.max(0.01, at(1)[1]);
      clear = Math.max(clear, Math.min(0.85, share * (0.9 + 0.2 * rng())));
    }
    const pts = [0, 0.3, 0.6, 0.85, 1].map(at), tip = pts[4];
    const rs = r0 * (0.85 + 0.3 * rng());
    _lbTube(G.S, pts, rs, rs * 0.3, 0.6 + 0.3 * tip[1] / H);
    if (G.canes) for (let k = 0; k < 4; k++) G.canes.push({ a: pts[k], b: pts[k + 1], ra: rs * (1 - 0.7 * k / 4), rb: rs * (1 - 0.7 * (k + 1) / 4) });
    G.shoots.push({ a: at(P.ground ? 0.06 : 0.82), b: tip }, ...(P.ground ? [{ a: at(0), b: at(0.4) }] : []));
    const turn = rng() * 6.283;
    for (let j = 0; j < kids; j++) {
      const f = clear + (0.95 - clear) * (j + 0.3 + 0.4 * rng()) / kids;
      const tg = _lbUnit(_lbAdd(at(Math.min(1, f + 0.05)), at(Math.max(0, f - 0.05)), -1));
      const p = at(f);
      // A mat's shoots stand up from its limbs to the top of the mound there.
      const len = P.ground ? Math.max(0.15 * R, 0.8 * 6.283 * _lbLen2(p[0], p[2]) / N)
        : P.form === 'mat' ? Math.max(0.15 * H, H * _wdEnvelope('mat', Math.min(1, _lbLen2(p[0], p[2]) / R)) - p[1])
        : reach * (1 - 0.35 * f);
      _wdChild(G, p, tg, len * (0.8 + 0.4 * rng()), rs * (1 - 0.6 * f) * 0.55,
               (quota - 1) / kids, turn + j * 2.39996);
    }
  }
}

// ── the leaves on the shoots ────────────────────────────────────────────────

// One spray: a card `w` wide and `h` long from `A` along `T`, `S` across it.
function _wdCard(F, A, T, S, w, h, shade) {
  const base = F.pos.length / 3, hw = w / 2;
  for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
    const k = (u - 0.5) * w;
    F.pos.push(A[0] + S[0] * k + T[0] * h * v, A[1] + S[1] * k + T[1] * h * v,
               A[2] + S[2] * k + T[2] * h * v);
    const c = shade * (v ? 1.06 : 0.9);              // lighter toward its tip
    F.col.push(c, c, c); F.uv.push(u, v);
  }
  F.idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
  return hw;
}

// How many of its `n` sprays each shoot carries: by its length. Where some go
// on into others (`on`: 22h-habit.js), a shoot's end with fewer than two is
// given what it lacks by the fullest: one alone is drawn in when it is seen
// edge on (22f-spraylook.js), and left a bare stick with its berries on (V4.76).
function _woodyShares(n, shoots, lens) {
  const total = lens.reduce((x, y) => x + y, 0) || 1, ends = shoots.filter((s) => !s.on).length;
  const least = ends < shoots.length ? Math.min(2, Math.floor(0.7 * n / ends)) : 0;
  let owed = 0, lack = 0;
  const has = lens.map((l) => { owed += n * l / total; const m = Math.floor(owed); owed -= m; return m; });
  const full = has.map((m, i) => i).sort((a, b) => has[b] - has[a] || a - b);
  shoots.forEach((s, i) => { if (!s.on && has[i] < least) { lack += least - has[i]; has[i] = least; } });
  for (let was = 0; lack > 0 && lack !== was;) {
    was = lack;
    for (const i of full) if (lack > 0 && has[i] > (shoots[i].on ? 1 : least)) { has[i]--; lack--; }
  }
  return has;
}

const WOODY_SHORT = 0.33;      // how far short of its shoot's end the last pictured branch end starts, a share of its own length
function _woodyLeaves(G) {
  const P = G.P, rng = G.rng, F = G.F, sp = P.spray, end = P.sprig;
  const w = sp.w * P.L * P.gain, h = end ? end.h * P.gain : sp.h * P.L * P.gain;
  const lens = G.shoots.map(s => _lbLen(s.b[0] - s.a[0], s.b[1] - s.a[1], s.b[2] - s.a[2]) + h * 0.5);
  const shares = _woodyShares(P.cards, G.shoots, lens);
  G.shoots.forEach((s, si) => {
    const n = shares[si];
    if (n < 1) return;
    let dir = _lbUnit(_lbAdd(s.b, s.a, -1));
    // (A brush's leaves stand even on a shoot that leans out and down: 22h-habit.js.)
    if (P.stand && dir[1] < P.stand) dir = _lbMix(_lbUnit([dir[0], 0, dir[2]]), [0, 1, 0], Math.sqrt(1 - P.stand * P.stand), P.stand);
    const u = _lbUnit(_lbCross(dir, Math.abs(dir[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), wv = _lbCross(dir, u);
    const turn = rng() * 6.283;
    let first = null;
    for (let k = 0; k < n; k++) {
      // The last spray continues the shoot; the others stand off round it.
      // (`on`: the wood goes on past this one, and they all stand off it. `short`: where it stops for its last
      // picture, settled before what the wood cost was known and so how long a picture is: 22h-habit.js _hbWood.)
      const f = n === 1 ? 0.55 : k / (n - 1), tipward = k === n - 1 && !s.on;
      let at = _lbMix(s.a, s.b, 1 - f * 0.9, f * 0.9);
      if (end) {                                  // the last starts a third of itself short of the shoot's end, and so hides it
        const run = _wdClamp(1 - (tipward && s.short || WOODY_SHORT * h) / Math.max(1e-3, lens[si] - h * 0.5), 0, 1), g = n === 1 ? run : f * run;
        at = _lbMix(s.a, s.b, 1 - g, g);
      }
      // (Round it; or to its two sides, where its branches lie flat: 22g-conifers.js.)
      const psi = P.flat ? (k % 2 ? Math.PI : 0) + (rng() - 0.5) * 2 * P.flat : turn + k * 2.39996, off = tipward ? 0.15 : P.wands ? 0.3 : 0.6;
      const e = _lbMix(u, wv, Math.cos(psi), Math.sin(psi));
      const D = [dir[0] + e[0] * off, dir[1] + e[1] * off + (rng() - 0.65) * 0.35, dir[2] + e[2] * off];
      // In the crown's shade a leaf is darker: by how far out and up it is.
      const b0 = P.base == null ? 0.3 : P.base;
      const rho = G.out ? G.out(at) : P.ground ? 0.85 + 0.15 * at[1] / P.H        // a carpet's top is all in the light
        : _lbLen2(_lbLen2(at[0], at[2]) / P.R, (at[1] - b0 * P.H) / ((1 - b0) * P.H));
      const shade = (0.5 + 0.45 * Math.pow(_wdClamp(rho, 0, 1), 2)) * (0.92 + 0.16 * rng());
      // It faces the sky and the open side of the crown, where its light comes from.
      const out = _lbUnit([at[0], 0.001, at[2]]);
      // How much a card faces the sky rather than out (a tree's are its own).
      const up = P.ground ? 1.3 : P.faceUp == null ? 0.7 : P.faceUp, side = 1.3 - up;
      let Nn = _lbUnit([out[0] * side + (rng() - 0.5) * 0.8, up + (rng() - 0.5) * 0.6,
                        out[2] * side + (rng() - 0.5) * 0.8]);
      // The last two on an end lie across each other: from wherever it is seen, one is not edge on.
      if (end && k > n - 3 && !s.on) {
        if (!first) first = Nn;
        else { const x = _lbCross(dir, first), l = _hbLen(x); if (l > 0.2) Nn = _lbMix(x, x, (x[0] * Nn[0] + x[1] * Nn[1] + x[2] * Nn[2] < 0 ? -1 : 1) / l, 0); }
      }
      // (On an upright wand every one runs up beside its shoot, and only turns about it to face the light: 22h-habit.js.)
      if (P.wands) { const d = _lbUnit(D); Nn = _lbUnit(_lbAdd(Nn, d, -(d[0] * Nn[0] + d[1] * Nn[1] + d[2] * Nn[2]))); }
      const dn = D[0] * Nn[0] + D[1] * Nn[1] + D[2] * Nn[2];
      const T = _lbUnit(_lbAdd(D, Nn, -dn)), S = _lbCross(Nn, T);
      // A tree's sprays are smaller where its crown narrows (03e-crowns.js).
      const ks = G.cardScale ? G.cardScale(at) : 1;
      if (end) {
        // The last lies along its shoot, so the bare stem runs inside its leaves and not beside them.
        const lies = tipward ? _lbUnit(_lbAdd(Nn, dir, -(dir[0] * Nn[0] + dir[1] * Nn[1] + dir[2] * Nn[2]))) : Nn;
        woodySprigCard(G, end, at, tipward ? dir : T, lies, P.gain * ks * (0.88 + 0.24 * rng()), shade, rng);
        continue;
      }
      const hh = h * ks * (0.8 + 0.4 * rng());
      _wdCard(F, at, T, S, w * ks * (0.85 + 0.3 * rng()), hh, shade);
      G.tips.push(_lbAdd(at, T, hh)); G.feet.push(at);
    }
  });
  woodyOuterFirst(F, P);
}

// The cards in the order they are drawn: the outermost first. A crown is five
// or six cards deep, and what a nearer card has covered the graphics card need
// not work out again: a shrub filling the picture took half the time (V4.64).
function woodyOuterFirst(F, P) {
  const n = F.idx.length / 6, far = new Float64Array(n), at = new Uint32Array(n);
  for (let i = 0; i < n; i++) {
    let x = 0, y = 0, z = 0;
    for (let k = 0; k < 6; k++) { const v = 3 * F.idx[6 * i + k]; x += F.pos[v]; y += F.pos[v + 1]; z += F.pos[v + 2]; }
    far[i] = _lbLen(x / P.R, 2 * (y - 3 * P.H) / P.H, z / P.R); at[i] = i;
  }
  at.sort((a, b) => far[b] - far[a] || a - b);
  const idx = [];
  for (const i of at) { const f = 6 * i; idx.push(F.idx[f], F.idx[f + 1], F.idx[f + 2], F.idx[f + 3], F.idx[f + 4], F.idx[f + 5]); }
  F.idx = idx;
}

// ── the body ────────────────────────────────────────────────────────────────

// Where flowers and fruit go: the outermost third of `pts` (a plant flowers
// where its shoots reach the light, and a cluster among the leaves behind
// them would not be seen), from `floor` of the way up, into the unit frame,
// in an order that spreads any few of them round the crown (15b-anchors.js):
// dealt in turn from its eight sides, at random within each. By every 37th of
// them, which the flowers then stepped through by sevens, a cinquefoil's
// sixty-three were all but eleven on one side of it (V4.64).
function woodyEnds(P, pts, sxz, sy, floor) {
  const far = Float64Array.from(pts, (q) => _lbLen2(_lbLen2(q[0], q[2]) / P.R, q[1] / P.H));
  const cut = far.slice().sort()[Math.floor(pts.length * 0.67)] || 0;
  const ends = pts.filter((q, i) => far[i] >= cut)
    .map(q => ({ x: q[0] * sxz, y: q[1] * sy, z: q[2] * sxz }))
    .filter(e => e.y >= floor);
  const rnd = _lcg(17 + ends.length * 31), sides = [[], [], [], [], [], [], [], []], out = [];     // 01b-surface.js
  for (const e of ends) {
    const s = sides[Math.floor((Math.atan2(e.z, e.x) / 6.2832 + 0.5) * 8) % 8], at = Math.floor(rnd() * (s.length + 1));
    s.push(s[at]); s[at] = e;                          // a shuffle as it is filled
  }
  for (let i = 0; out.length < ends.length; i++) for (const s of sides) if (i < s.length) out.push(s[i]);
  return out;
}

// Where a part made by hand goes (22k-woodyparts.js, V4.57): every one of
// `pts`, the twig ends, WITH where its twig starts (`feet`), which woodyEnds
// forgets. With the line a blossom runs along its shoot and a catkin lies on
// its twig; with only the end a cluster stood upright in the air beside it.
// Into the unit frame as [{x, y, z, fx, fy, fz, len}], `len` the twig's length
// in the body's own metres; the outermost first, and those under `floor` of
// the way up after all the rest. (`root`: where on the wood that twig starts, and
// `T` and `N` how its card lies, where it says.)
function woodySites(P, pts, feet, sxz, sy, floor) {
  const far = Float64Array.from(pts, (q) => _lbLen2(_lbLen2(q[0], q[2]) / P.R, q[1] / P.H) + (q[1] * sy >= floor ? 4 : 0));
  return pts.map((q, i) => i).sort((a, b) => far[b] - far[a]).map((i) => {
    const q = pts[i], f = feet[i];
    return { x: q[0] * sxz, y: q[1] * sy, z: q[2] * sxz, fx: f[0] * sxz, fy: f[1] * sy, fz: f[2] * sxz,
             len: _lbLen(q[0] - f[0], q[1] - f[1], q[2] - f[2]), root: f.root ? [f.root[0] * sxz, f.root[1] * sy, f.root[2] * sxz] : null, T: f.T, N: f.N };
  });
}

// Both, for a body: `userData.crown` and `userData.sites`, each worked out when it is
// first asked for, which for most of a wood's trees it never is. Until then its twigs
// are numbers in a row, which a thread hands to the page without copying: a park of 150
// trees has half a million of them, and as things they took the page two seconds to
// read (V4.86). `pts`, `feet`, `floor`: as woodySites; the ends' floor is the same.
function woodyTwigs(geo, P, pts, feet, sxz, sy, floor) {
  const at = new Float64Array(15 * pts.length), put = (k, v) => { at[k] = v ? v[0] : NaN; at[k + 1] = v ? v[1] : NaN; at[k + 2] = v ? v[2] : NaN; };
  for (let i = 0, k = 0; i < pts.length; i++, k += 15) { const f = feet[i]; put(k, pts[i]); put(k + 3, f); put(k + 6, f.root); put(k + 9, f.T); put(k + 12, f.N); }
  geo.userData.twigs = { R: P.R, H: P.H, sxz: sxz, sy: sy, floor: floor, at: at };
  woodySays(geo.userData);
}
function woodySays(data) {
  const W = data.twigs, at = W.at, three = (k) => (isNaN(at[k]) ? undefined : [at[k], at[k + 1], at[k + 2]]);
  const each = (of) => Array.from({ length: at.length / 15 }, (_, i) => of(15 * i)), pts = () => each(three);
  const feet = () => each((k) => Object.assign(three(k + 3), { root: three(k + 6), T: three(k + 9), N: three(k + 12) }));
  const once = (name, make) => {
    const said = (v) => { Object.defineProperty(data, name, { value: v, enumerable: true, writable: true }); return v; };
    Object.defineProperty(data, name, { configurable: true, get: () => said(make()) });
  };
  once('crown', () => woodyEnds(W, pts(), W.sxz, W.sy, W.floor));
  once('sites', () => woodySites(W, pts(), feet(), W.sxz, W.sy, W.floor));
}

// What makes two shrubs' bodies the same geometry: the species, its numbers and
// how far grown this one is; and whether it wears a bark of its own
// (22e-woodybark.js), so the same species drawn by rule is its own.
function woodyKeyFor(p) {
  const d = p && p.drawn;
  if (STYLISED || !d || d.body !== 'woody' || WOODY_FORMS.indexOf(d.form) < 0) return null;
  return ['woody', p.genus || '', p.species || '', d.form, d.mature_h, d.mature_w, d.stems,
          d.leaf_m, d.leaf_shape, d.arrangement, d.crown || '', d.clear || 0,
          woodySizeKey(d)].join('|') + (window.woodyBarkKey ? woodyBarkKey(p) : '') + (window.woodyHabitKey ? woodyHabitKey(p) : '');
}

// What the leaves' cards are to wear: a branch end's pictures, which are taken
// for the month (22f-spraylook.js), or a painted spray.
function woodyWears(geo, P, F, sy, sxz) {
  if (!P.sprig) { geo.userData.cut = P.spray; return; }
  const a = new Float32Array(F.along);
  for (let i = 0; i < a.length; i += 4) { a[i] *= sxz; a[i + 1] *= sy; a[i + 2] *= sxz; }
  geo.setAttribute('aAlong', new THREE.BufferAttribute(a, 4));
  const side = new Float32Array(F.side.length);
  for (let i = 0; i < side.length; i += 2) { side[i] = F.side[i] * sxz; side[i + 1] = F.side[i + 1]; }
  geo.setAttribute('aSide', new THREE.BufferAttribute(side, 2));
  geo.userData.sprig = P.sprig;
}

function _wdGeometry(B, sy, sxz) {
  const g = new THREE.BufferGeometry(), pos = new Float32Array(B.pos.length);
  for (let i = 0; i < B.pos.length; i += 3) {
    pos[i] = B.pos[i] * sxz; pos[i + 1] = B.pos[i + 1] * sy; pos[i + 2] = B.pos[i + 2] * sxz;
  }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(B.col, 3));
  g.setIndex(B.idx);
  if (typeof _hdNormals === 'function') g.setAttribute('normal', new THREE.BufferAttribute(_hdNormals(pos, g.index.array), 3));      // the same ones, sooner (15id-handgeo.js)
  else g.computeVertexNormals();
  if (B.wd) woodFrame(g, B, sxz);                 // where each vertex is on its own stem (02f-bark.js)
  return g;
}

// The body for the shrubs sharing a key: {foliageGeo, stemGeo} in the unit
// frame every shrub is placed in (base at 0, height 1), `v` one of its random
// builds. The leaves and the stems are two meshes, as the baked shrub's are:
// the stems take the bark's colour, and stand alone when the leaves are down.
function buildWoodyGeo(p, v) {
  const d = p.drawn, P = _woodyPlan(d, QUALITY, p);
  const bark = window.woodyBarkFor && woodyBarkFor(p);
  const G = { P, p, S: Object.assign(_lbNew(), { wd: [] }), F: Object.assign(_lbNew(), { uv: [], along: [], side: [] }), shoots: [], tips: [], feet: [],
              rng: mulberry32(hashPid((p.genus || '') + (p.species || '') + d.form) + 131 * v),
              tube: Math.max(0.004, P.H * 0.0022),       // a branch thinner than this is a strip
              canes: bark && bark.prickles ? [] : null, thorny: (bark && bark.prickles && bark.prickles.twigs) || 1.7 };
  if (P.crown) {                                  // its own outline (V3.63)
    G.env = (t) => _wdCrownEnvelope(P.crown, t, P.clear);
    G.bias = P.ground ? _WD_GROUND_BIAS : _WD_CROWN_BIAS[P.crown];   // a carpet spreads every way
  }
  const hb = !P.low && window.woodyHabitFor && woodyHabitFor(p);                  // how it branches: 22h-habit.js
  if (hb) { G.env = G.env || ((t) => _wdEnvelope(P.form, t)); _hbShrub(G, hb); } else _woodyStems(G);
  if (G.canes) woodyPrickles(G, bark.prickles);                                  // 22e-woodybark.js
  // The leaves get what the stems left of the budget.
  _woodyBranchEnds(P, p, Math.max(200, P.budget - G.S.idx.length / 3));
  _woodyLeaves(G);
  let top = 0.01, half = 0.01;
  for (const B of [G.S, G.F]) {
    for (let i = 0; i < B.pos.length; i += 3) {
      top = Math.max(top, B.pos[i + 1]);
      half = Math.max(half, _lbLen2(B.pos[i], B.pos[i + 2]));
    }
  }
  // Into the unit frame: as tall as recorded, and as wide. The outline was
  // built to both, so the two scales differ by a few percent at most.
  const sy = 1 / top, sxz = sy * _wdClamp(P.R / half * top / P.H, 0.75, 1.3);
  const foliageGeo = _wdGeometry(G.F, sy, sxz), stemGeo = _wdGeometry(G.S, sy, sxz);
  foliageGeo.setAttribute('uv', new THREE.Float32BufferAttribute(G.F.uv, 2));
  // Where flowers and fruit go: the ends of the leafy shoots, or of the bare
  // twigs when the leaves are down, from a quarter of the way up; and every end
  // with its twig, for the parts made by hand, with how much larger than life
  // the leaves are drawn beside them.
  const low = P.form === 'mat' ? 0 : 0.25;
  woodyTwigs(foliageGeo, P, G.tips, G.feet, sxz, sy, low);
  woodyTwigs(stemGeo, P, G.shoots.map(s => s.b), G.shoots.map(s => s.a), sxz, sy, low);
  for (const g of [foliageGeo, stemGeo]) { g.userData.unitHalfWidth = half * sxz; g.userData.gain = P.gain; }
  woodyWears(foliageGeo, P, G.F, sy, sxz);
  foliageGeo.userData.woody = { triangles: (G.F.idx.length + G.S.idx.length) / 3,
                                stemTriangles: G.S.idx.length / 3, plan: P,
                                shoots: G.shoots.length };
  return { foliageGeo, stemGeo, vertexColorBark: true };
}

// ── the shrub layer (moved here from 04-quality.js, which was at its ceiling) ─

// Shrub archetypes are profile-specific (growth form, red-stem dogwood…), so
// they're cached by (profile × variant × quality) like trees rather than the
// flat ARCH.shrub array. Each is {foliageGeo, stemGeo}: the leaves and the
// woody stems, each shaded/coloured separately.
const SHRUB_VARIANTS = 3;
const SHRUB_CACHE = new Map();
// `morph` is the species' leaf characters and `vkey` their baked-variant name
// (02-plants.js variantKeyFor), or the shrub's own key and the shrub itself
// when it is drawn from its numbers. Both belong in the cache key: they select
// a DIFFERENT geometry, so leaving them out would hand a rose the dogwood's
// leaves whenever the two shared a profile and variant.
const shrubArchKey = (prof, v, vkey) => prof.id + '_' + v + '_' + vkey + '_q' + QUALITY;
function getShrubArch(prof, v, vkey, morph, own) {
  const key = shrubArchKey(prof, v, vkey);
  let a = SHRUB_CACHE.get(key);
  if (a) return a;
  a = (own && buildWoodyGeo(morph, v)) ||
      (useGLB() && window.glbShrubArch && window.glbShrubArch(prof.form, vkey)) ||
      buildShrubGeo(mulberry32(13 + v * 97 + prof.id.charCodeAt(0) * 7), prof,
                    morph);
  SHRUB_CACHE.set(key, a);
  return a;
}

// The shrubs of `list` by what one mesh can draw.
function shrubBuckets(list, month) {
  const buckets = {};
  for (const p of list) {
    const prof = shrubProfileFor(p);
    const v = hashPid(p.plant_id) % SHRUB_VARIANTS;
    const own = woodyKeyFor(p);                        // its own numbers (V3.49)
    const vkey = own || variantKeyFor(p, 'shrub');
    const bark = barkClassFor(p), surf = leafSurfaceFor(p);
    const bk = prof.id + '_' + v + '_' + vkey + '_' + bark + '_' + surf + woodyWornKey(p, month);
    (buckets[bk] = buckets[bk]
      || { prof, v, vkey, bark, surf, own, leaves: 'shrubLeaf', morph: own ? p : morphOf(p, 'shrub'), items: [] })
      .items.push(p);
  }
  return buckets;
}
function shrubArchOf(b) { return getShrubArch(b.prof, b.v, b.vkey, b.morph, b.own); }
// What the leaves of a bucket's shrubs, or trees (04-quality.js), are drawn with.
function crownMaterial(b, cut) {
  if (cut && cut.none) return lateBlank();                     // (nothing yet: 28o-late.js)
  return surfaceMaterial(MAT_PRESETS[b.leaves], b.leaves === 'needle' ? '' : b.surf, true, cut);
}

function buildShrubLayer(list, month, year, terrain) {
  if (!list || !list.length) return;
  const buckets = shrubBuckets(list, month);
  for (const key in buckets) {
    const { prof, bark, surf, items } = buckets[key];
    const arch = shrubArchOf(buckets[key]);
    const places = items.map(p => spreadPlacements(p, year));
    const total = places.reduce((s, pl) => s + pl.length, 0);
    // Both paths carry colours (the GLB's baked shade, the procedural gradient).
    // Without `true` they were off, and no shrub drew either until V2.96 (F188).
    // A shrub drawn from its numbers wears its leaves' outline (_wdSpray).
    const cut = crownLook(arch.foliageGeo, items[0], month);   // 22f-spraylook.js
    const foliage = instancedMesh(arch.foliageGeo, total,
      crownMaterial(buckets[key], cut));
    wearCut(foliage, cut, buckets[key], month);
    const stems = arch.stemGeo
      ? instancedMesh(arch.stemGeo, total,
                      woodMaterial(items[0], bark, arch.stemGeo, !!arch.vertexColorBark))
      : null;
    if (stems) stems.renderOrder = WOOD_ORDER;                 // over the shadow it stands in (02f-bark.js)
    // Woody stems take the species' own bark colour where the seed data has
    // one — which is how red-osier dogwood gets its red, generalised from the
    // genus special case that used to be the only way to say so.
    const stemHex = woodColour(items[0], arch.stemGeo, items.length && items[0].bark_color
      ? items[0].bark_color : (prof.redStems ? '#b5402e' : '#6b5236'));
    const names = new Array(total), ids = new Array(total);
    let idx = 0;
    items.forEach((p, ii) => {
      const c = unitXZ(arch.foliageGeo, Math.max(0.25, p.canopy_m));
      const h = bodyHeightOf(p);
      const rotY0 = (indHash(p) % 628) / 100;
      const col = bodyColor(p, month);                 // 01d-season.js
      const scol = fadeToward(stemHex, p.opacity);
      // Leaves down (V3.46); a branch end stays, as its twigs and their buds (V4.64).
      const lf = stems && leafless(p, month) && !(cut && cut.sprig) ? 0.001 : 1;
      places[ii].forEach((pl, k) => {
        const m = pl.mul, x = p.x + pl.dx, wy = p.y + pl.dz;
        const rotY = rotY0 + (k ? pl.dx : 0);
        const gy = terrainHeightAt(x, wy, terrain);
        if (!k && window.noteVineHost) {
          noteVineHost(p, [arch.foliageGeo, arch.stemGeo], x, gy, -wy, c * m, h * m, rotY);
        }
        setInst2(foliage, idx, x, gy, -wy, c * m * lf, h * m * lf, c * m * lf, rotY, col);
        if (stems) setInst2(stems, idx, x, gy, -wy, c * m, h * m, c * m, rotY, scol);
        names[idx] = p.common_name || '';
        ids[idx] = p.plant_id;
        idx++;
      });
    });
    foliage.userData.pick = names;
    foliage.userData.pickId = ids;
    // Pick from the stems too, the way trees already do from the trunk: a
    // deciduous shrub in winter is nothing BUT stems, and it should still name
    // and open on a click.
    if (stems) { stems.userData.pick = names; stems.userData.pickId = ids; }
    plantsGroup.add(foliage);
    if (stems) plantsGroup.add(stems);
  }
}

window.woodyKeyFor = woodyKeyFor;
window.buildWoodyGeo = buildWoodyGeo;

// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── A petal that is not a paper cut-out (V4.34, F358) ───────────────────────
//
// The owner, 19 December 2026: the plants, *"particularly flowering ones"*,
// are to be far more real. Photographed at an insect's distance (the plan's
// sheet), a flower was the right count of petals in the right colour, and
// every petal was one flat kite of two triangles in one flat colour: a
// blanketflower was an orange paper star with a ball on it.
//
// A real petal differs from that in four ways a person sees without knowing
// they see them, and each is one term here:
//
//   * **its outline**: a ray floret is a strap with a blunt end, a rose's
//     petal is broadest near its tip and narrows to a claw, a phlox's is
//     notched;
//   * **its curve**: it rises from the flower's centre and bends back toward
//     its tip, and across its width it is cupped (a rose) or rolled (a ray),
//     so light falls across it and no two petals of a flower are lit alike;
//   * **its colour is not one colour**: deeper toward the throat, paler and
//     thinner at the edge, a line down the middle where the midvein runs;
//   * **the centre is made of things**: a composite's disc is hundreds of
//     florets, the outer ring open and dusted with pollen, the middle still
//     closed and darker; a rose's or an anemone's is a boss of stamens.
//
// The colour is carried on the geometry as RGBA, four components on purpose:
// 01c-leaves.js reads a THREE-component colour as baked shade (and takes its
// brightness back out of the pigment), and a four-component one is left
// alone as pigment. The species' own colour still arrives per instance and
// multiplies it, so one geometry serves every flower of its form.
//
// What it costs is counted. A petal here is 16 triangles (`fine`) or 6
// (`mid`) where the old one was 2 to 4, and a bed of asters in August is
// seventy thousand rays: so 15-florets.js hands out the detail by a budget
// for the whole scene (PETAL_BUDGET), fine first to the kinds with the fewest
// flowers (the big solitary ones a person looks at), then mid, and past the
// budget the old flat petal, which takes the gradient at no cost.
//
// What nothing records, and is a stated estimate here, the same for every
// species (P9): how far a petal cups and recurves, how much deeper its base
// is than its tip, how many stamens are drawn.

// Triangles the scene's petals may spend above what the flat ones would, at
// Balanced and at Lifelike.
const PETAL_BUDGET = [0, 90000, 220000];
const PETAL_TIERS = { flat: 0, mid: 1, fine: 2 };

// A petal's half-width at `t` along it, 0 to 1 of its widest.
function _petalProfile(shape, t) {
  if (shape === 'narrow') {
    // A strap: quickly to its width, parallel, a blunt rounded end.
    const up = Math.min(1, Math.pow(t / 0.16, 0.7));
    const end = t > 0.84 ? Math.sqrt(Math.max(0, 1 - Math.pow((t - 0.84) / 0.16, 2))) : 1;
    return up * (0.86 + 0.14 * Math.sin(Math.PI * t)) * end;
  }
  if (shape === 'notched') {
    // Broadest at three quarters, from a narrow claw.
    return Math.pow(Math.sin(Math.PI * Math.pow(t, 1.25) * 0.5 + (t > 0.78 ? (t - 0.78) * 1.2 : 0)), 0.85)
      * (t > 0.96 ? 0.82 : 1);
  }
  // oval, reflexed, lipped: broadest past the middle, a rounded tip.
  return Math.pow(Math.sin(Math.PI * Math.pow(t, 0.82)), 0.72);
}

// One petal in the old one's frame: flat in XZ, base at the origin, tip out
// along +x, `len` long and `wid` wide, rising by `lift` to its tip. `rows`
// along it and `cols` across. Returns {pos, col, idx} appended to `out`.
function _petalInto(out, len, wid, lift, shape, rows, cols, turn) {
  const base = out.pos.length / 3;
  const cup = shape === 'narrow' ? -0.16 : (shape === 'reflexed' ? -0.1 : 0.3);
  const back = shape === 'reflexed' ? 1.1 : (shape === 'narrow' ? 0.3 : 0.22);
  const cs = Math.cos(turn || 0), sn = Math.sin(turn || 0);
  for (let r = 0; r <= rows; r++) {
    const t = r / rows;
    let w = 0.5 * wid * (r === 0 ? 0.14 : _petalProfile(shape, t));
    if (r === rows) w = Math.max(w, 0.5 * wid * (shape === 'narrow' ? 0.34 : 0.2));
    // Up from the centre, then back toward the tip.
    let y = lift * Math.pow(t, 0.8) * 1.25 - back * len * Math.pow(Math.max(0, t - 0.45), 2);
    for (let c = 0; c <= cols; c++) {
      const u = cols ? (c / cols) * 2 - 1 : 0;                // -1 … 1 across
      let x = len * t;
      // A notch at the tip: the middle of the last row drawn back.
      if (shape === 'notched' && r === rows) x -= len * 0.13 * (1 - Math.abs(u));
      // A rounded tip: the corners of the last row drawn back.
      else if (r === rows) x -= len * (shape === 'narrow' ? 0.04 : 0.07) * u * u;
      const z = u * w;
      const yy = y + cup * w * (u * u - 0.5);
      out.pos.push(x * cs - z * sn, yy, x * sn + z * cs);
      // Pigment: deeper at the throat, a midvein, a paler thin edge.
      let v = 0.8 + 0.26 * Math.pow(t, 0.7);
      if (cols >= 2 && Math.abs(u) < 0.01 && r > 0 && r < rows) v *= 0.9;
      if (Math.abs(u) > 0.99) v *= 1.05;
      if (r === 0) v *= 0.82;
      out.col.push(v, v, v, 1);
    }
  }
  const n = cols + 1;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const a = base + r * n + c, b = a + 1, d = a + n, e = d + 1;
      out.idx.push(a, b, d, b, e, d);
    }
  }
}

function _petalGeo(out) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(out.pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(out.col, 4));
  g.setIndex(out.idx);
  g.computeVertexNormals();
  return g;
}

// The old flat petal's geometry given the gradient (the `flat` tier, past the
// budget): position-only in, RGBA out, by how far each vertex is from the
// flower's centre.
function petalTint(geo) {
  const p = geo.attributes.position, col = [];
  for (let i = 0; i < p.count; i++) {
    const t = Math.min(1, Math.hypot(p.getX(i), p.getZ(i)) / 0.5);
    const v = 0.8 + 0.26 * Math.pow(t, 0.7);
    col.push(v, v, v, 1);
  }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
  return geo;
}

// One floret in 15-florets.js's frame (1.0 across, facing +y), at `tier`.
function lifelikeFloret(petals, shape, symmetry, tier) {
  const fine = tier >= PETAL_TIERS.fine;
  const rows = fine ? 4 : 3, cols = fine ? 2 : 1;
  const out = { pos: [], col: [], idx: [] };
  const n = Math.max(1, Math.min(60, petals || 5));
  if (symmetry === 'bilateral') {
    // A pea's flower: the banner standing behind, two wings forward at its
    // sides, the keel a boat between them. A mint's or a penstemon's, an
    // upper lip and a lower: the same four parts, differently proportioned.
    const lipped = shape === 'lipped';
    const part = (len, wid, lift, shp, rz, ry) => {
      const sub = { pos: [], col: [], idx: [] };
      _petalInto(sub, len, wid, lift, shp, rows, cols, 0);
      const g = _petalGeo(sub);
      g.rotateZ(rz); if (ry) g.rotateY(ry);
      const p = g.attributes.position, c = g.attributes.color, b = out.pos.length / 3;
      for (let i = 0; i < p.count; i++) {
        out.pos.push(p.getX(i), p.getY(i), p.getZ(i));
        out.col.push(c.getX(i), c.getY(i), c.getZ(i), 1);
      }
      for (const k of g.index.array) out.idx.push(b + k);
      g.dispose();
    };
    part(0.54, lipped ? 0.5 : 0.64, 0.1, lipped ? 'oval' : 'notched', 0.85);        // banner / upper lip
    for (const s of [-1, 1]) part(0.44, 0.26, 0.05, 'oval', 0.18, s * 0.8);         // wings
    part(0.42, lipped ? 0.42 : 0.2, -0.04, lipped ? 'notched' : 'oval', -0.45);     // keel / lower lip
    return _petalGeo(out);
  }
  const len = 0.5, lift = shape === 'narrow' ? 0.05 : 0.12;
  const wid = Math.min(0.62, (2 * Math.PI * len * 0.62) / n) * (shape === 'narrow' ? 1.0 : 1.18);
  let k = n * 7919 + shape.length * 31;
  const rnd = () => ((k = (k * 1664525 + 1013904223) >>> 0) / 4294967296);
  for (let i = 0; i < n; i++) {
    // No two petals of a flower alike: each a little longer or shorter, a
    // little higher or lower, a hair off its place round the ring.
    const j = fine ? 1 : 0.6;
    _petalInto(out, len * (1 - 0.1 * j * rnd()), wid * (1 - 0.12 * j * rnd()),
               lift * (0.6 + 0.9 * rnd()), shape, rows, cols,
               (i / n) * Math.PI * 2 + (rnd() - 0.5) * 0.5 * j / n * 2.2);
  }
  // A full flower's second rank (many-rayed heads overlap a row behind).
  return _petalGeo(out);
}

// ── the centre ──────────────────────────────────────────────────────────────

// A composite's disc: a low dome of florets set in spirals. The colour runs
// from the darker, still-closed middle to a brighter ring of open florets at
// the rim, speckled, and each floret stands a little proud. In the old frame:
// radius 0.20 for a head, 0.11 otherwise.
function lifelikeDisc(arch, symmetry, tier, petals) {
  const head = arch === 'head';
  const fine = tier >= PETAL_TIERS.fine;
  if (!head && fine && symmetry !== 'bilateral' && petals > 0 && petals <= 12) return _stamenBoss();
  const r = head ? 0.20 : 0.11, hgt = head ? 0.9 : 0.55;
  const seg = fine ? 18 : 10, rings = fine ? 7 : 4;
  const pos = [], col = [], idx = [];
  let k = 977;
  const rnd = () => ((k = (k * 1664525 + 1013904223) >>> 0) / 4294967296);
  pos.push(0, r * hgt * Math.cos(0), 0); col.push(0.62, 0.62, 0.62, 1);
  for (let j = 1; j <= rings; j++) {
    const th = (j / rings) * Math.PI * 0.55;
    for (let i = 0; i < seg; i++) {
      const a = (i / seg) * Math.PI * 2 + j * 0.35;          // the spirals' twist
      // Each floret a bump: alternate vertices stand proud.
      const bump = 1 + (fine ? 0.07 : 0.04) * (((i + j) & 1) ? 1 : -0.4);
      pos.push(Math.sin(th) * Math.cos(a) * r * bump, Math.cos(th) * r * hgt * bump,
               Math.sin(th) * Math.sin(a) * r * bump);
      const f = j / rings;
      const v = (0.6 + 0.5 * Math.pow(f, 1.5)) * (0.86 + 0.28 * rnd()) * (((i + j) & 1) ? 1.08 : 0.9);
      col.push(v, v, v * (0.9 + 0.1 * f), 1);
    }
  }
  for (let i = 0; i < seg; i++) idx.push(0, 1 + (i + 1) % seg, 1 + i);
  for (let j = 1; j < rings; j++) {
    for (let i = 0; i < seg; i++) {
      const a = 1 + (j - 1) * seg + i, b = 1 + (j - 1) * seg + (i + 1) % seg;
      idx.push(a, b, a + seg, b, b + seg, a + seg);
    }
  }
  return _petalGeo({ pos, col, idx });
}

// A boss of stamens for a simple open flower (a rose, an anemone, a
// cinquefoil): a low cushion and a ring of filaments standing round it, each
// ending in an anther. Drawn in the flower's centre colour.
let _STAMEN_GEO = null;
function _stamenBoss() {
  if (_STAMEN_GEO) return _STAMEN_GEO;
  const pos = [], col = [], idx = [];
  const tri = (a, b, c) => idx.push(a, b, c);
  // The cushion (the pistils), low and a shade deeper.
  const seg = 10, R = 0.07;
  pos.push(0, 0.05, 0); col.push(0.72, 0.78, 0.6, 1);
  for (let i = 0; i < seg; i++) {
    const a = (i / seg) * Math.PI * 2;
    pos.push(Math.cos(a) * R, 0.012, Math.sin(a) * R); col.push(0.6, 0.66, 0.5, 1);
  }
  for (let i = 0; i < seg; i++) tri(0, 1 + (i + 1) % seg, 1 + i);
  // Filaments: thin three-sided threads leaning out, an anther on each.
  let k = 4099;
  const rnd = () => ((k = (k * 1664525 + 1013904223) >>> 0) / 4294967296);
  const N = 14;
  for (let s = 0; s < N; s++) {
    const a = (s / N) * Math.PI * 2 + rnd() * 0.3;
    const r0 = 0.05 + rnd() * 0.02, r1 = 0.12 + rnd() * 0.05, h = 0.1 + rnd() * 0.05;
    const bx = Math.cos(a) * r0, bz = Math.sin(a) * r0, tx = Math.cos(a) * r1, tz = Math.sin(a) * r1;
    const w = 0.006, b = pos.length / 3;
    for (let m = 0; m < 3; m++) {
      const q = a + m * 2.094;
      pos.push(bx + Math.cos(q) * w, 0.01, bz + Math.sin(q) * w); col.push(0.85, 0.85, 0.7, 1);
      pos.push(tx + Math.cos(q) * w * 0.7, h, tz + Math.sin(q) * w * 0.7); col.push(1.0, 1.0, 0.9, 1);
    }
    for (let m = 0; m < 3; m++) {
      const m2 = (m + 1) % 3;
      tri(b + m * 2, b + m * 2 + 1, b + m2 * 2); tri(b + m2 * 2, b + m * 2 + 1, b + m2 * 2 + 1);
    }
    // The anther: a small eight-faced bead, the pollen's brighter colour.
    const c = pos.length / 3, ar = 0.017;
    const pts = [[0, ar * 1.3, 0], [ar, 0, 0], [0, 0, ar * 0.7], [-ar, 0, 0], [0, 0, -ar * 0.7], [0, -ar * 0.8, 0]];
    for (const p of pts) {
      const px = p[0] * Math.cos(a) - p[2] * Math.sin(a), pz = p[0] * Math.sin(a) + p[2] * Math.cos(a);
      pos.push(tx + px, h + p[1], tz + pz); col.push(1.25, 1.2, 0.85, 1);
    }
    for (let m = 0; m < 4; m++) {
      tri(c, c + 1 + (m + 1) % 4, c + 1 + m); tri(c + 5, c + 1 + m, c + 1 + (m + 1) % 4);
    }
  }
  _STAMEN_GEO = _petalGeo({ pos, col, idx });
  return _STAMEN_GEO;
}

// Which tier each bucket of florets gets, cheapest kinds first.
// `buckets`: [{count, petals, disc}] (flowers, petals to a flower, whether
// each has a centre drawn), returns their tiers in order. What a tier costs
// above the flat petal and the old dome: PETAL_COST, in triangles to a petal
// and to a centre (counted off the geometry built above; a centre's is the
// dearer of the disc and the boss of stamens). Pure: the test runs it under
// Node.
const PETAL_COST = { mid: [3, 20], fine: [13, 170] };
function petalTiers(buckets, budget) {
  const cost = (b, c) => b.count * (Math.max(1, b.petals) * c[0] + (b.disc ? c[1] : 0));
  const order = buckets.map((b, i) => i)
    .sort((x, y) => cost(buckets[x], PETAL_COST.fine) - cost(buckets[y], PETAL_COST.fine));
  const tiers = buckets.map(() => PETAL_TIERS.flat);
  let left = budget;
  for (const i of order) {
    const fine = cost(buckets[i], PETAL_COST.fine), mid = cost(buckets[i], PETAL_COST.mid);
    if (fine <= left) { tiers[i] = PETAL_TIERS.fine; left -= fine; }
    else if (mid <= left) { tiers[i] = PETAL_TIERS.mid; left -= mid; }
  }
  return tiers;
}

if (typeof window !== 'undefined') {
  window.lifelikeFloret = lifelikeFloret;
  window.lifelikeDisc = lifelikeDisc;
  window.petalTiers = petalTiers;
  window.petalTint = petalTint;
}
if (typeof module !== 'undefined') module.exports = { petalTiers, PETAL_TIERS, PETAL_BUDGET, PETAL_COST, _petalProfile };

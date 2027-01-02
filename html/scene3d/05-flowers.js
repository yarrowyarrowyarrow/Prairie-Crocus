// Part of the Prairie Crocus 3D viewer, split out of the former
// single html/scene3d.html <script> (V2.24). Loaded as an ordered
// CLASSIC script by the bootstrap in scene3d.html — it shares the
// global scope with its siblings (THREE/OrbitControls/mergeGeometries
// are globals set by the bootstrap), so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── Flowers (V1.90; oriented V2.29) ─────────────────────────────────────────
// One instanced quad per bloom, in the plant's real flower colour, shaped by a
// per-form canvas texture and — since V2.29 — HELD AT THE ATTITUDE ITS FORM
// ACTUALLY HOLDS (_FLOWER_ATTITUDE below) rather than turned to face the
// camera. Shown only when the scene's month falls inside the bloom window.
const FLOWER_FORMS = ['daisy', 'rays', 'spike', 'plume', 'umbel', 'globe',
                      'cluster', 'bell', 'trumpet', 'cattail', 'pea', 'whorl',
                      'star', 'cross', 'lily'];
// ── graminoid seed heads (V2.33, F66) ───────────────────────────────────────
// A grass is identified by its SEED HEAD. Every blade in the catalogue is
// recorded `linear` and all 79 grasses, sedges and rushes carried
// flower_form='plume', so one generic spray stood for the whole group and there
// was nothing on screen separating a big bluestem from a wire rush. These are
// the forms `inflorescence_form` (schema v52) records, drawn in PROFILE like
// the spike and the cattail. `cattail_spike` reuses the cattail texture, which
// already draws exactly that.
const GRAMINOID_FORMS = ['turkey_foot', 'one_sided_raceme', 'open_panicle',
                         'contracted_spike', 'nodding_raceme', 'bristly',
                         'sedge_cluster', 'rush_umbel'];
let FLOWER_TEX = null;

function makeFlowerTexture(form) {
  // Graminoid seed heads live in 12-seedheads.js — eight more drawings in here
  // would have taken this file past its ceiling, and they are a coherent group
  // with their own reason to exist (F66). It loads after this one, which is
  // fine: makeFlowerTexture is only ever called from buildFlowers at
  // scene-build time, never at load time.
  if (window.makeGraminoidTexture) {
    const gt = window.makeGraminoidTexture(form);
    if (gt) return gt;
  }
  const s = 64, cv = document.createElement('canvas');
  cv.width = cv.height = s;
  const g = cv.getContext('2d');
  g.clearRect(0, 0, s, s);
  g.fillStyle = '#ffffff';
  const cx = s / 2, cy = s / 2;
  const dot = (x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); };
  if (form === 'daisy') {
    const petals = 10, R = s * 0.30;          // aster ray florets
    for (let i = 0; i < petals; i++) {
      const a = i / petals * Math.PI * 2;
      g.save(); g.translate(cx + Math.cos(a) * R * 0.6, cy + Math.sin(a) * R * 0.6);
      g.rotate(a); g.beginPath();
      g.ellipse(0, 0, s * 0.20, s * 0.075, 0, 0, Math.PI * 2); g.fill(); g.restore();
    }
    g.fillStyle = 'rgba(255,255,255,0.7)'; dot(cx, cy, s * 0.12);   // dim eye
  } else if (form === 'umbel') {
    for (let i = 0; i < 16; i++) {
      const a = i * 2.39996, rr = Math.sqrt(i / 16) * s * 0.40;
      dot(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr * 0.55, s * 0.055);
    }
  } else if (form === 'spike') {
    for (let i = 0; i < 7; i++) {
      const yy = s * 0.12 + i * s * 0.115;
      const w = s * (0.16 - 0.012 * i);
      g.beginPath(); g.ellipse(cx, yy, w, s * 0.075, 0, 0, Math.PI * 2); g.fill();
    }
  } else if (form === 'bell') {
    g.beginPath();
    g.moveTo(cx - s * 0.20, cy - s * 0.18);
    g.bezierCurveTo(cx - s * 0.24, cy + s * 0.30, cx + s * 0.24, cy + s * 0.30,
                    cx + s * 0.20, cy - s * 0.18);
    g.closePath(); g.fill();
    for (let i = 0; i < 3; i++) dot(cx - s * 0.12 + i * s * 0.12, cy + s * 0.24, s * 0.05);
  } else if (form === 'rays') {            // big sunflower-style composite
    const petals = 16, R = s * 0.40;
    for (let i = 0; i < petals; i++) {
      const a = i / petals * Math.PI * 2;
      g.save(); g.translate(cx + Math.cos(a) * R * 0.5, cy + Math.sin(a) * R * 0.5);
      g.rotate(a); g.beginPath();
      g.ellipse(0, 0, s * 0.24, s * 0.07, 0, 0, Math.PI * 2); g.fill(); g.restore();
    }
    g.fillStyle = 'rgba(255,255,255,0.6)'; dot(cx, cy, s * 0.19);   // dark disc hint
  } else if (form === 'plume') {           // feathery tapering spray (goldenrod, grass)
    for (let i = 0; i < 26; i++) {
      const t = i / 26, yy = s * 0.08 + t * s * 0.84;
      const spread = s * 0.22 * (1 - t) + s * 0.03;
      dot(cx + Math.sin(i * 1.7) * spread, yy, s * 0.045 * (1 - 0.4 * t));
    }
  } else if (form === 'globe') {           // dense spherical head (allium)
    for (let i = 0; i < 22; i++) {
      const a = i * 2.39996, rr = Math.sqrt(i / 22) * s * 0.36;
      dot(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr, s * 0.055);
    }
  } else if (form === 'trumpet') {         // 5-point tubular star (columbine, honeysuckle)
    const pts = 5, Ro = s * 0.40, Ri = s * 0.16;
    g.beginPath();
    for (let i = 0; i < pts * 2; i++) {
      const a = -Math.PI / 2 + i * Math.PI / pts, r = (i % 2 ? Ri : Ro);
      const x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r;
      i ? g.lineTo(x, y) : g.moveTo(x, y);
    }
    g.closePath(); g.fill();
    g.fillStyle = 'rgba(255,255,255,0.7)'; dot(cx, cy, s * 0.10);
  } else if (form === 'cattail') {         // brown emergent spike (Typha)
    // slim upper male spike tapering to a point
    g.beginPath();
    g.moveTo(cx - s * 0.035, s * 0.30);
    g.lineTo(cx + s * 0.035, s * 0.30);
    g.lineTo(cx + s * 0.016, s * 0.07);
    g.lineTo(cx - s * 0.016, s * 0.07);
    g.closePath(); g.fill();
    // fat female sausage with rounded ends
    const x0 = cx - s * 0.085;
    g.fillRect(x0, s * 0.34, s * 0.17, s * 0.50);
    dot(cx, s * 0.34, s * 0.085);
    dot(cx, s * 0.84, s * 0.085);
    // thin supporting stalk below
    g.fillRect(cx - s * 0.012, s * 0.84, s * 0.024, s * 0.15);
  } else if (form === 'pea') {             // legume raceme (lupine, vetch, milkvetch)
    const rows = 6;
    for (let i = 0; i < rows; i++) {
      const t = i / (rows - 1);
      const yy = s * 0.15 + t * s * 0.70;
      const w = s * (0.17 - 0.05 * t);     // wider toward the base
      g.beginPath(); g.ellipse(cx, yy - s * 0.03, w, s * 0.065, 0, 0, Math.PI * 2); g.fill();
      dot(cx - w * 0.5, yy + s * 0.03, s * 0.042);   // wings / keel
      dot(cx + w * 0.5, yy + s * 0.03, s * 0.042);
    }
  } else if (form === 'whorl') {           // tubular whorl (bee balm / Monarda)
    const florets = 14;
    for (let i = 0; i < florets; i++) {
      const a = i / florets * Math.PI * 2 + 0.2;
      const rr = s * 0.30 * (0.72 + 0.28 * (((i * 7) % 5) / 5));
      g.save(); g.translate(cx, cy); g.rotate(a); g.beginPath();
      g.ellipse(rr * 0.5, 0, s * 0.17, s * 0.032, 0, 0, Math.PI * 2); g.fill(); g.restore();
    }
    g.fillStyle = 'rgba(255,255,255,0.85)'; dot(cx, cy, s * 0.09);
  } else if (form === 'star') {            // 5 broad rounded petals (flax, geranium, phlox)
    const petals = 5, R = s * 0.34;
    for (let i = 0; i < petals; i++) {
      const a = -Math.PI / 2 + i / petals * Math.PI * 2;
      g.save(); g.translate(cx + Math.cos(a) * R * 0.52, cy + Math.sin(a) * R * 0.52);
      g.rotate(a + Math.PI / 2); g.beginPath();
      g.ellipse(0, 0, s * 0.135, s * 0.2, 0, 0, Math.PI * 2); g.fill(); g.restore();
    }
    g.fillStyle = 'rgba(255,255,255,0.6)'; dot(cx, cy, s * 0.085);
  } else if (form === 'cross') {           // 4 petals (mustard family — draba)
    const petals = 4, R = s * 0.3;
    for (let i = 0; i < petals; i++) {
      const a = i / petals * Math.PI * 2;
      g.save(); g.translate(cx + Math.cos(a) * R * 0.55, cy + Math.sin(a) * R * 0.55);
      g.rotate(a); g.beginPath();
      g.ellipse(0, 0, s * 0.17, s * 0.115, 0, 0, Math.PI * 2); g.fill(); g.restore();
    }
    dot(cx, cy, s * 0.06);
  } else if (form === 'lily') {            // 6 pointed tepals (lily, blue-eyed grass, camas)
    const tepals = 6, R = s * 0.44;
    for (let i = 0; i < tepals; i++) {
      const a = -Math.PI / 2 + i / tepals * Math.PI * 2;
      g.save(); g.translate(cx, cy); g.rotate(a);
      g.beginPath();
      g.moveTo(0, 0); g.lineTo(s * 0.07, -s * 0.13);
      g.lineTo(0, -R); g.lineTo(-s * 0.07, -s * 0.13);
      g.closePath(); g.fill(); g.restore();
    }
    g.fillStyle = 'rgba(255,255,255,0.55)'; dot(cx, cy, s * 0.08);
  } else { // cluster
    for (let i = 0; i < 11; i++) {
      const a = i * 2.39996, rr = Math.sqrt(i / 11) * s * 0.34;
      dot(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr, s * 0.10);
    }
  }
  const t = new THREE.CanvasTexture(cv);
  if (THREE.SRGBColorSpace) t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true;
  return t;
}

// Clamp a point sprite's on-screen size (V2.12). sizeAttenuation has no cap,
// so a bloom right at the bee camera's nose would otherwise fill the screen as
// a giant washed-out disc. String-replace on the stock points chunk — if the
// chunk ever changes in a three bump, the material just runs unclamped.
// `rides`: each point is on a plant and goes as that goes (15b-anchors.js ridesOn).
function clampPointSize(mat, px, rides) {
  mat.onBeforeCompile = (shader) => {
    if (rides) applyWindShader(shader, 0, 1, 'bends');
    shader.vertexShader = shader.vertexShader.replace(
      'gl_PointSize *= ( scale / - mvPosition.z );',
      'gl_PointSize *= ( scale / - mvPosition.z ); '
      + 'gl_PointSize = min( gl_PointSize, ' + px.toFixed(1) + ' );');
  };
  mat.customProgramCacheKey = () => 'pclamp' + px + (rides ? '|h' : '');
  return mat;
}

// Per-form bloom size — the LARGEST a head of this form is drawn — plus how many
// sprites to scatter per plant (denser = the plant reads as its flower colour
// when in bloom). Deliberately bigger than life: a real 3 cm aster disc would be
// invisible from across a yard, and a bloom you cannot see teaches nothing (P5).
const _FLOWER_SIZE = { rays: 0.42, plume: 0.34, spike: 0.34, umbel: 0.30,
                       globe: 0.32, trumpet: 0.30, bell: 0.24, daisy: 0.24,
                       cluster: 0.26, cattail: 0.7, pea: 0.34, whorl: 0.30,
                       star: 0.28, cross: 0.22, lily: 0.34,
                       // Seed heads are a large fraction of a grass — a big
                       // bluestem's turkey-foot really is a fifth of the plant.
                       turkey_foot: 0.34, one_sided_raceme: 0.26,
                       open_panicle: 0.36, contracted_spike: 0.30,
                       nodding_raceme: 0.32, bristly: 0.34,
                       sedge_cluster: 0.24, rush_umbel: 0.22 };
// …but a head must stay a fraction of its own plant. These were fixed metres per
// FORM, so a 0.6 m blanketflower and a 3 m sunflower both wore a 42 cm head: on
// the small one the bloom was 70% of the plant, a floating orange blob that made
// every small forb look broken in the species gallery. The per-sprite `aSize`
// attribute already exists for bloom-to-bloom variation, so scaling by the
// plant's own canopy costs nothing. The floor keeps a tiny alpine's flower
// visible at scene distance rather than shrinking it back out of existence.
const _FLOWER_REF_CANOPY = 1.1;      // the canopy _FLOWER_SIZE was tuned against
const _FLOWER_MIN_SCALE = 0.28;

// ── how a head is PRESENTED (V2.29) ─────────────────────────────────────────
// Blooms used to be camera-facing point sprites, so every flower in the scene
// always looked straight at you: a bed of asters was a wall of identical discs,
// a nodding onion never nodded, a lupine spike lay flat instead of standing up,
// and orbiting the view slid the whole meadow around like decals. Which way a
// flower faces is not decoration — it is a large part of how a species reads,
// and for a pollinator garden it is the functional bit (P5): a bee approaches an
// upturned daisy differently from a hanging bell.
//
// Heads are now real oriented quads. `tilt` is radians from straight-up, so 0 is
// face-to-the-sky and π is fully nodding; `jitter` is how much that varies bloom
// to bloom; `spin` faces the head outward from the plant's centre rather than
// at the camera.
// The card's attitude is decided by the VIEWPOINT ITS TEXTURE IS DRAWN FROM,
// not by a free reading of the flower. makeFlowerTexture draws some forms
// face-on (petals radiating from a centre — daisy, rays, star) and others in
// PROFILE, as a vertical arrangement seen from the side (spike, plume, pea,
// cattail, and bell, whose hanging shape is already drawn into the image). A
// profile drawing laid face-up is a flower lying on its back; a face-on drawing
// stood vertical is a disc edge-on to the sky. Getting this backwards for the
// bell was the first thing the render showed.
const _FLOWER_ATTITUDE = {
  // ── drawn FACE-ON: the card presents its face ────────────────────────────
  // Flat-topped inflorescences present upward — that is what makes them
  // landing platforms for the flies and short-tongued bees that use them.
  umbel:   { tilt: 0.12, jitter: 0.18 },
  cluster: { tilt: 0.22, jitter: 0.30 },
  globe:   { tilt: 0.10, jitter: 0.35 },
  // Composites track the light: mostly up, tipped outward.
  daisy:   { tilt: 0.42, jitter: 0.28 },
  rays:    { tilt: 0.50, jitter: 0.22 },
  cross:   { tilt: 0.35, jitter: 0.30 },
  star:    { tilt: 0.38, jitter: 0.30 },
  whorl:   { tilt: 0.55, jitter: 0.25 },
  // Tubular faces look outward and slightly down — how a columbine or a
  // honeysuckle actually meets a hovering pollinator.
  trumpet: { tilt: 1.05, jitter: 0.35, spin: true },
  lily:    { tilt: 0.95, jitter: 0.40, spin: true },
  // ── drawn in PROFILE: the card stands vertical, turned outward ───────────
  spike:   { tilt: 1.50, jitter: 0.16, spin: true },
  pea:     { tilt: 1.50, jitter: 0.16, spin: true },
  plume:   { tilt: 1.48, jitter: 0.22, spin: true },
  cattail: { tilt: 1.57, jitter: 0.05, spin: true },
  // The harebell/nodding-onion hang is IN the texture, so the card that shows
  // it is the vertical one; tipping the card down as well hides the shape.
  bell:    { tilt: 1.52, jitter: 0.20, spin: true },
  // Graminoid seed heads are all drawn in profile and stand on a culm, so they
  // take the vertical card. The two that lean are the ones that lean in life:
  // a brome's raceme nods and a blue grama's comb tips over.
  turkey_foot:      { tilt: 1.50, jitter: 0.10, spin: true },
  one_sided_raceme: { tilt: 1.32, jitter: 0.22, spin: true },
  open_panicle:     { tilt: 1.48, jitter: 0.20, spin: true },
  contracted_spike: { tilt: 1.54, jitter: 0.10, spin: true },
  nodding_raceme:   { tilt: 1.30, jitter: 0.26, spin: true },
  bristly:          { tilt: 1.50, jitter: 0.18, spin: true },
  sedge_cluster:    { tilt: 1.50, jitter: 0.14, spin: true },
  rush_umbel:       { tilt: 1.50, jitter: 0.14, spin: true },
};
const _FLOWER_ATTITUDE_DEF = { tilt: 0.5, jitter: 0.3 };
let FLOWER_QUAD = null;              // shared 2-triangle plane, +Z is the face

function buildFlowers(plants, month, terrain) {
  const ALL_FORMS = FLOWER_FORMS.concat(GRAMINOID_FORMS);
  if (!FLOWER_TEX) {
    FLOWER_TEX = {};
    for (const f of ALL_FORMS) FLOWER_TEX[f] = makeFlowerTexture(f);
    // cattail_spike is the cattail drawing under the name the catalogue uses.
    FLOWER_TEX.cattail_spike = FLOWER_TEX.cattail;
  }
  const byForm = {}; ALL_FORMS.forEach(f => byForm[f] = []);
  const modelled = [], carded = [], nodding = [];
  _simpleBlooms = [];
  for (const p of plants || []) {
    // A grass's inflorescence_form (schema v52) supersedes its flower_form,
    // which stays 'plume' for every graminoid because that column feeds the
    // pollinator logic and a wind-pollinated grass offers a bee nothing.
    const form = (p.inflorescence_form && p.inflorescence_form !== 'cattail_spike')
      ? p.inflorescence_form : p.flower_form;
    // A body that carries its flowers as cards needs only their colour: a
    // poplar's catkins are recorded flower_form 'none', which the pollinator
    // logic reads, and are still drawn (15c-woodybloom.js, V3.50).
    const carries = window.woodyBloomApplies && woodyBloomApplies(p);
    // A grass drawn from its own head carries it (03f-tufts.js, V3.51).
    if (window.tuftKeyFor && tuftKeyFor(p)) continue;
    // A flower recorded by its characters is drawn from them whatever its
    // flower_form, which stays the pollinator logic's: a sarsaparilla's umbels
    // and a snakeroot's spikes were recorded 'none' there, and never drawn (V3.67b).
    const described = window.floretsApply && floretsApply(p);
    if (!p.flower_color || (!byForm[form] && !carries && !described)) continue;
    if ((p.opacity ?? 1) < 0.25) continue;            // not-yet-present plants
    const bs = p.bloom_start || 0;
    // A seed head is not a bloom: prairie grasses hold theirs from flowering
    // right through the winter, and that persistence is most of what a grass
    // contributes to a yard from October to April. So a graminoid's head runs
    // to its FRUIT window's end, not its bloom's.
    const be = p.inflorescence_form
      ? Math.max(p.bloom_end || 0, p.fruit_end || 0, 12) : (p.bloom_end || 0);
    // …and through the winter on its dry stems (01d-season.js, V3.46).
    if (!bs || ((month < bs || month > be) && !holdsSeedHead(p))) continue;
    // A flower that hangs (15f-nodding.js, V3.67b); a calla's spathe (23b-pondforms.js).
    if (window.noddingApplies && noddingApplies(p)) { nodding.push(p); continue; }
    if (window.pondOwnsFlower && pondOwnsFlower(p)) continue;
    // A species that records its flower as CHARACTERS gets built rather than
    // stamped (15-florets.js, schema v53). Everything else — 4 flowering
    // species the seed data doesn't describe, every graminoid seed head, and
    // the whole scene at Stylised — keeps the billboard below, which is why
    // partial coverage of the new fields is never a broken plant (P9).
    if (window.floretsApply && window.floretsApply(p)) {
      // A shrub drawn from its own numbers carries each cluster as one
      // cut-out card on its shoots (15c-woodybloom.js, V3.49).
      (carries ? carded : modelled).push(p);
      continue;
    }
    byForm[form].push(p);
  }
  if (modelled.length) window.buildFlorets(modelled, month, terrain);
  if (carded.length) window.buildWoodyBlooms(carded, month, terrain);
  if (nodding.length) window.buildNodding(nodding, month, terrain);
  const _fc = new THREE.Color();
  for (const form of ALL_FORMS) {
    const list = byForm[form];
    if (!list.length) continue;
    const isCattail = form === 'cattail';
    const att0 = _FLOWER_ATTITUDE[form] || _FLOWER_ATTITUDE_DEF;
    const pos = [], col = [], siz = [], tilts = [], spins = [];
    // Per-bloom pick data — the flower quads carried none, so a bloom was the
    // one part of a plant that could not be clicked.
    // Measured honestly (inspect_probe.html?sweep=1): on a 588-point grid this
    // changes the hit rate by ZERO, because a bloom sits above a body that is
    // already pickable and resolves to the same plant. What it fixes is the
    // narrower case of a head held clear of its own foliage — a nodding onion
    // or blazingstar scape — where the flower really is the only target. The
    // tolerance spiral in 01-core.js is what fixed the general complaint.
    const who = [];
    for (const p of list) {
      const gy = terrainHeightAt(p.x, p.y, terrain);
      // The height the body is DRAWN at (04-quality.js), so a bloom sits on
      // a capped groundcover rather than above it (V2.88).
      const h = Math.max(0.05, bodyHeightOf(p));
      const top = gy + h * (isCattail ? 0.96 : 0.9);
      const rad = Math.max(0.12, p.canopy_m * 0.5);
      // How big this species' heads are relative to the form's maximum.
      const pscale = Math.max(_FLOWER_MIN_SCALE,
                              Math.min(1, (p.canopy_m || 0.5) / _FLOWER_REF_CANOPY));
      _fc.set(p.flower_color);
      const seed = hashPid(p.plant_id || 1);
      // Fewer, better-spread heads than before: they used to pile into one
      // uniform disc. Now sqrt-spaced across the canopy for even areal density,
      // with real vertical spread + per-bloom size variation so a plant reads as
      // several distinct flowers (V2.13 de-blob).
      const n = isCattail ? 1 + (seed % 3)
              : qn(p.plant_type === 'tree' ? 10
                 : p.plant_type === 'shrub' ? 8
                 : p.plant_type === 'grass' ? 5 : 7);
      // A vine's blooms are on its leaves, wherever it climbed (V2.89).
      const va = (window.vineAnchorsFor && vineAnchorsFor(p))
        || (window.succulentAnchorsFor && succulentAnchorsFor(p));   // V2.93
      for (let k = 0; k < n; k++) {
        const j1 = ((seed + k * 97) % 997) / 997;
        const j2 = ((seed + k * 53) % 991) / 991;
        const j3 = ((seed + k * 29) % 983) / 983;
        const a = j1 * Math.PI * 2;
        const rr = isCattail ? rad * 0.22 * j2
                             : rad * (0.12 + 0.9 * Math.sqrt(j2));  // even areal spread
        const dy = isCattail ? 0 : (j3 - 0.5) * Math.max(0.14, h * 0.3);
        const q = va && va[(k * (va.length % 7 ? 7 : 1) + (seed >>> 0)) % va.length];   // never 2 of 14 (V3.67c)
        const sz = isCattail ? 1
                 : pscale * (0.6 + 0.85 * (((seed + k * 17) % 100) / 100));
        // Attitude, jittered per bloom so a plant is not a rank of clones.
        const j4 = ((seed + k * 41) % 977) / 977;
        const tilt = att0.tilt + (j4 - 0.5) * 2 * att0.jitter;
        // A succulent's anchor is where the bloom's top is (V2.93): a card held
        // upright hangs below it, one lying face-up sits on it.
        const qy = q && (q.top ? q.y - 0.5 * sz * (_FLOWER_SIZE[form] || 0.24)
                                     * Math.abs(Math.sin(tilt)) : q.y);
        if (q) pos.push(q.x + q.nx * 0.03, qy, q.z + q.nz * 0.03);
        else pos.push(p.x + Math.cos(a) * rr, top + dy, -(p.y + Math.sin(a) * rr));
        col.push(_fc.r, _fc.g, _fc.b);
        siz.push(sz);
        tilts.push(tilt);
        // `spin: true` forms are read from the side, so face them AWAY from the
        // plant's centre — `a` is the bloom's own bearing from that centre, and
        // +π aligns the card's outward normal with it. The rest get a free spin.
        spins.push(att0.spin ? a + Math.PI : j4 * Math.PI * 2);
        who.push(p);
      }
    }
    // Oriented quads, not camera-facing points: each head is placed with the
    // attitude its form actually holds (see _FLOWER_ATTITUDE).
    if (!FLOWER_QUAD) FLOWER_QUAD = new THREE.PlaneGeometry(1, 1);
    const base = _FLOWER_SIZE[form] || 0.24;
    const mat = new THREE.MeshBasicMaterial({
      map: FLOWER_TEX[form], color: 0xffffff,
      // NOT vertexColors. The per-bloom colour rides on InstancedMesh's
      // instanceColor, which three.js multiplies in on its own. Asking for
      // vertexColors as well makes the shader read a `color` ATTRIBUTE that a
      // plain PlaneGeometry does not have — it comes through as zero and every
      // flower in the scene renders black.
      transparent: true, alphaTest: 0.4, depthWrite: false,
      side: THREE.DoubleSide,
    });
    mat.onBeforeCompile = (shader) => applyWindShader(shader, 0, 1, 'bends');      // on its stem (15b-anchors.js, V5.44)
    mat.customProgramCacheKey = () => 'bloom|h';
    // MeshBasic, deliberately: a flower's colour is its whole point, and
    // shading a two-triangle card by a normal it does not really have made
    // half of every bed read as grey. Points were unlit too, so this keeps
    // the look while gaining the orientation.
    const mesh = instancedMesh(FLOWER_QUAD, pos.length / 3, mat, false);
    const q = new THREE.Quaternion(), e = new THREE.Euler();
    const v = new THREE.Vector3(), s = new THREE.Vector3(), m = new THREE.Matrix4();
    const c = new THREE.Color();
    for (let i = 0; i < siz.length; i++) {
      const size = base * siz[i];
      v.set(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]);
      s.set(size, size, size);
      // The plane's face is +Z, so rotating X by -π/2 puts it face-up; adding
      // the form's tilt from there leans or nods it. Y spins it about the
      // stem — outward from the plant for the forms read from the side, and
      // free for the rest so a bed is not a rank of clones.
      e.set(-Math.PI / 2 + tilts[i], spins[i], 0, 'YXZ');
      q.setFromEuler(e);
      m.compose(v, q, s);
      mesh.setMatrixAt(i, m);
      mesh.setColorAt(i, c.setRGB(col[i * 3], col[i * 3 + 1], col[i * 3 + 2]));
    }
    // Same contract the plant-body layers use (04-quality.js): `pick` names the
    // instance for the hover tip, `pickId` keys it for the dossier card.
    _simpleBlooms.push(flowersStand(mesh, who));
  }
  lightBlooms();
}

// At night the simple blooms softly luminesce (additive, and a quarter larger) so
// they read like moonlit / moth-pollinated flowers instead of vanishing into the
// dark. A change of light, so that nothing is built again for it: until V4.86 a
// slider that crossed dusk built the whole yard.
let _simpleBlooms = [];
let _nightQuad = null;
function lightBlooms() {
  if (sceneNight && !_nightQuad) _nightQuad = new THREE.PlaneGeometry(1.25, 1.25);
  for (const m of _simpleBlooms) {
    const as = sceneNight ? _nightQuad : FLOWER_QUAD;       // (each has rows of its own beside them: whose it is)
    m.geometry.setAttribute('position', as.attributes.position);
    if (!as.boundingSphere) as.computeBoundingSphere();
    m.geometry.boundingSphere = as.boundingSphere.clone(); m.boundingSphere = null;
    m.material.blending = sceneNight ? THREE.AdditiveBlending : THREE.NormalBlending;
  }
}

// The placed structures: bee hotel, brush pile, pond, rain barrel. V3.22 took
// this out with the splat code it sat between, and every scene push threw here,
// after the plants and before the sun, the shadows and the camera (V3.37).
function buildStructures(group, structures, month) {
  const own = [], things = [];
  for (const s of structures || []) {
    const thing = typeof thingFor === 'function' && thingFor(s);  // 02m-things.js, V5.12
    if (thing) { things.push(...thing); continue; }
    if (s.on_wall && buildWallObject(group, s, month)) continue;  // 02d, V3.76
    // A bench and the fire pit are drawn by the viewer (02e-furniture.js,
    // V4.29), the rest from their Blender models (09-models.js), and a box as
    // the fallback.
    const solids = typeof furnitureFor === 'function' && furnitureFor(s);
    const glb = solids || (window.glbStructure && window.glbStructure(s));
    if (glb) {
      glb.position.set(s.x, thingFoot(s, lastTerrain), -s.y);                    // 02y-shelter.js
      glb.userData.structId = s.struct_id;            // probes find it by this
      structureWinter(glb, month);
      if (solids) own.push(solids); else group.add(glb);
      continue;
    }
    const size = Math.max(0.3, s.size_m || 1), h = Math.max(0.3, s.height_m || 1);
    const mesh = new THREE.Mesh(
      new THREE.BoxGeometry(size, h, Math.max(0.1, s.width_m || size)),
      new THREE.MeshStandardMaterial({ color: 0x8d6e63, roughness: 0.9 }));
    mesh.position.set(s.x, terrainHeightAt(s.x, s.y, lastTerrain) + h / 2, -s.y);
    if (s.bearing_deg != null) mesh.rotation.y = (90 - s.bearing_deg) * Math.PI / 180;
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.userData.structId = s.struct_id;
    group.add(mesh);
  }
  if (typeof doorThings === 'function') things.push(...doorThings(group));      // your house's front door (V5.36, 02qa-doors.js)
  if (own.length) furnitureJoined(group, own);                 // V4.92, 02e-furniture.js
  if (things.length) thingsJoined(group, things);
}

// Winter on a structure (V3.70): its water ices and its soft or flat parts take
// the snow, as the drawn surfaces and the roofs do (02c-site.js). The models
// carry fixed colours and no texture coordinates, so it is colour, not the
// ground's snow painting. Until then a pond stayed open blue water and a native
// lawn patch stayed green through January (the V3.69 review). By part name:
// the Blender builders name them (scripts/blender/assetlib/structures.py).
const _STRUCT_ICE = new Set(['water']);
const _STRUCT_SNOW = new Set(['turf', 'soil', 'mulch', 'mound', 'ash', 'gravel', 'roof', 'seat']);
function structureWinter(g, month) {
  if (!seasonSnow(month)) return;
  g.traverse((o) => {
    if (!o.isMesh || !o.material) return;
    if (_STRUCT_ICE.has(o.name)) {
      o.material.color.set(0xcbd9e4); o.material.roughness = 0.35;
    } else if (_STRUCT_SNOW.has(o.name)) {
      o.material.color.set(0xeef2f5); o.material.roughness = 0.85;
    }
  });
}

// Render the CURRENT scene from the CURRENT camera into an off-size frame and
// hand back a data URL. This is what lets the sprite gallery build a contact
// sheet: push a specimen, snapshot it, repeat — every tile drawn by the real
// viewer with the real geometry, materials, lighting and season, each framed to
// its own plant. Comparing sprites side by side is the only way to notice that
// two of them are the same sprite, which is a thing a one-at-a-time menu hides
// completely.
//
// JPEG by default: a 480-tile sheet of PNGs is tens of megabytes of data URL and
// the sky means there is no transparency to preserve. `alone`: nobody looks at
// the live view, and it is not drawn again after (V4.90): in software that frame
// took longer than the picture.
window.permaSnapshot = function (opts) {
  opts = opts || {};
  const w = Math.max(16, Math.min(2048, Math.round(opts.width || 320)));
  const h = Math.max(16, Math.min(2048, Math.round(opts.height || w)));
  const prev = new THREE.Vector2();
  renderer.getSize(prev);
  const prevAspect = camera.aspect;
  // The DRAWING BUFFER is w x pixelRatio, and the ratio is pinned once at boot
  // to min(devicePixelRatio, 1.5) — so a snapshot's real resolution has always
  // depended on the machine it ran on, which is fine for a 320px gallery tile
  // and useless for print. F69 sets it explicitly and restores it, which is
  // what gets a ~300 dpi page image out of a viewport-sized capture.
  const prevRatio = renderer.getPixelRatio();
  const ratio = Math.max(1, Math.min(4, opts.pixelRatio || 0));
  // A still is of what the eye is near now, not of what the loop last chose
  // (V4.35, 15h-clusters.js).
  eyeRange();                                                 // 01-core.js (V5.31)
  if (typeof nearBloomsNow === 'function') nearBloomsNow();
  if (typeof handNearNow === 'function') handNearNow();       // 15j-byhand.js (V4.48)
  if (typeof woodyPartsNow === 'function') woodyPartsNow();   // 22k-woodyparts.js (V4.57)
  if (typeof thingsNow === 'function') thingsNow();           // 02m-things.js (V5.12)
  if (typeof bladesNow === 'function') bladesNow();           // 02r-blades.js (V5.12)
  if (typeof insectsNow === 'function') insectsNow();         // 21h-goings.js (V5.30), on the plants that stand now
  let url = '';
  try {
    if (ratio) renderer.setPixelRatio(ratio);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.render(scene, camera);
    url = renderer.domElement.toDataURL(opts.mime || 'image/jpeg',
                                        opts.quality || 0.82);
  } catch (e) {
    url = '';
  }
  // Always restore, even if toDataURL threw — a half-resized renderer would
  // leave the live view stretched for the rest of the session.
  if (ratio) renderer.setPixelRatio(prevRatio);
  renderer.setSize(prev.x, prev.y, false);
  camera.aspect = prevAspect;
  camera.updateProjectionMatrix();
  if (!opts.alone) renderer.render(scene, camera);
  return url;
};

// Whether the baked GLB archetypes have finished loading. The gallery waits on
// this before snapshotting: models arrive asynchronously and trigger their own
// scene rebuild, so a contact sheet built too early would be a sheet of the
// procedural FALLBACK geometry, silently mislabelled as what the app renders.
// MODEL_STATE is a `let` in 09-models.js, which loads AFTER this chunk. Classic
// scripts share one global lexical scope, so it is readable here at call time —
// but a top-level `let` is in its temporal dead zone until its own script
// evaluates, and `typeof` on a TDZ binding throws rather than saying
// 'undefined'. try/catch is the honest guard.
window.permaModelsReady = function () {
  try {
    return MODEL_STATE !== 'loading' && !(typeof thingsWaiting === 'function' && thingsWaiting());
  } catch (e) {
    return false;                 // 09-models.js has not evaluated yet
  }
};

// ── hooks ───────────────────────────────────────────────────────────────────

// Free the GPU resources a scene rebuild leaves behind. Without this the
// per-rebuild instance buffers and fresh ground/boundary/building geometries
// pile up in VRAM on every slider move until a weak GPU runs out and crashes.
// Shared archetype geometry (TREE_CACHE/ARCH/GEO) and materials (MATS) are
// reused across rebuilds, so they are skipped. `living`: all that other months
// are drawn with ({has}, 28i-stands.js), of which nothing goes, nor the graphics
// card's copy of it.
function disposeDesignGroup(group, living) { if (group) atOnce(disposeSteps(group, living)); }
// What the builders keep from scene to scene, and nobody throws away with one: {geo, mat}.
function buildersKeep() {
  // Every shared archetype is reused across rebuilds and must NOT be disposed:
  // the trees', the shrubs' and the herbs' bodies and all ARCH variant arrays, of
  // each Detail that has any (04-quality.js bodiesHeld).
  const geo = new Set(bodiesHeld()), mat = new Set();
  for (const mats of [MATS, ...DETAIL.mats]) if (mats) for (const m of Object.values(mats)) mat.add(m);
  for (const k in GEO) geo.add(GEO[k]);
  // GLB master geometries (09-models.js) survive cache clears — a quality (or
  // models-ready) rebuild clears the caches above, but the masters are re-served.
  if (window.glbSharedGeos) for (const g of window.glbSharedGeos()) geo.add(g);
  if (typeof siteSharedGeos === 'function') for (const g of siteSharedGeos()) geo.add(g);      // 02h-groundlook.js
  if (typeof bladesShared === 'function') for (const g of bladesShared()) geo.add(g);      // 02r-blades.js (V5.12)
  // The models made by hand and their materials (15j-byhand.js), and the pictures
  // of a woody plant's parts (22k-woodyparts.js, V4.57).
  for (const own of [window.handShared ? window.handShared() : null, window.woodyPartsShared ? window.woodyPartsShared() : null, typeof looseShared === 'function' ? looseShared() : null]) {
    if (own) { own.geos.forEach(g => geo.add(g)); own.mats.forEach(m => mat.add(m)); }
  }
  mat.add(GROUND_MAT); mat.add(GROUND_SNOW_MAT); mat.add(GROUND_DORMANT_MAT);      // the meadow's texture lives on, and its winter's and October's
  for (const m of siteSharedMats()) mat.add(m);    // 02c-site.js (V3.45)
  if (typeof thingsShared === 'function') for (const m of thingsShared()) mat.add(m);      // 02m-things.js (V5.12)
  return { geo: geo, mat: mat };
}
// The same some meshes at a time (04-quality.js atOnce), beside months that go on being drawn.
const _NO_ROWS = new THREE.InstancedBufferAttribute(new Float32Array(0), 16);
function* disposeSteps(group, living) {
  const lives = (x) => !!living && living.has(x), all = [];
  const { geo: sharedGeo, mat: sharedMat } = buildersKeep();
  group.traverse(obj => { all.push(obj); });
  for (let i = 0; i < all.length; i++) {
    const obj = all[i], geo = obj.geometry;
    if (living && i % 16 === 0) yield;
    if (obj.isInstancedMesh) {                          // frees instance buffers only, and not what another month's rows are too (22kb-partlist.js)
      if (lives(obj.instanceMatrix)) obj.instanceMatrix = _NO_ROWS;
      if (lives(obj.instanceColor)) obj.instanceColor = null;
      obj.dispose();
    }
    if (geo && !sharedGeo.has(geo) && !lives(geo)) {
      // A made plant's mesh has the numbers of its model and one row of its own (15j-byhand.js _hdOwn): what
      // another month wears of them stays on the card.
      if (living) {
        for (const name in geo.attributes) if (lives(geo.attributes[name])) delete geo.attributes[name];
        if (lives(geo.index)) geo.index = null;
      }
      geo.dispose();
    }
    const m = obj.material;
    if (m) for (const mm of (Array.isArray(m) ? m : [m]))
      if (mm && !sharedMat.has(mm) && !lives(mm)) mm.dispose();
  }
}

// Reaching here means the whole module body executed without throwing — the
// hooks are about to register and the 8s "couldn't start" timeout will be
// cancelled. If the log shows 'module-eval-start' but not this line, something
// between the two threw (and should have surfaced via the error handler).
window._pinglog && window._pinglog('registering hooks (boot OK)');

let lastSceneObj = null;     // last full scene, so a quality change can re-render
// What a builder asks of a scene beside what it is given.
function sceneSays(sc) {
  lastSceneObj = sc;
  lastOrigin = sc.origin || null;
  lastMonth = sc.month || 6;
  sceneMonth = sc.month || 6;         // bloom-gating + the seasonal-tour HUD
  sceneSeason = sc.season || null;    // 01d-season.js: before anything is built
  sceneNight = !!sc.is_night;         // set before buildPlants so flowers night-glow (lightBlooms)
  lastYear = sc.year || 0;
  lastBounds = sc.bounds;
  lastFocus = sc.focus || null; lastViews = sc.views || null;   // V3.43
  lastTerrain = sc.terrain || null;
}
// All that stands of a scene, put into `designGroup` one builder after the other. It
// stops wherever another month may be drawn before the next (V4.88, 28i-stands.js).
function* sceneSteps(sc) {
  buildGround(designGroup, sc);
  yield;
  yield* siteSteps(designGroup, sc);    // V3.45: surfaces, lines, the street (02c-site.js)
  buildBoundary(designGroup, sc.boundary, sc.terrain);
  yield;
  buildBuildings(designGroup, sc.buildings, sc.terrain, sc.month);
  yield;
  yield* plantsSteps(designGroup, sc.plants, sc.month, sc.year, sc.terrain);
  yield;
  buildStructures(designGroup, sc.structures, sc.month);
}
window.permaSetScene = function (sc) {
  if (!sc || !sc.bounds) return;
  const groundWas = lastTerrain;
  if (typeof HAND_ASKS !== 'undefined' && !sc.part) HAND_ASKS.build++;   // 15id-handgeo.js: what is asked for from here on is this scene's (some of a yard's plants are on the way to it: 28n-waves.js)
  // One that has been put together already takes its place (28i-stands.js); any other is built, here and now.
  const stood = typeof standTake === 'function' && standTake(sc);
  if (!stood) {
    if (designGroup) { scene.remove(designGroup); disposeDesignGroup(designGroup, typeof standLiving === 'function' ? standLiving() : null); }
    designGroup = new THREE.Group();
    scene.add(designGroup);
    if (typeof HAND_ASKS !== 'undefined') HAND_ASKS.by = new Set();
    DETAIL.now = DETAIL.wanted;
    sceneSays(sc);
  }
  // The site's real wind for this month, and the lee of its own windbreaks
  // (F68). Uniforms only, so this re-aims every plant in the yard without
  // rebuilding or recompiling anything.
  if (window.applySceneWind) applySceneWind(sc.wind);
  if (!stood) atOnce(sceneSteps(sc));
  if (!stood && typeof standsStill === 'function') standsStill(designGroup);   // 01f-still.js (one that was put together already does)
  if (sc.is_night) setNight();
  else { setDay(); if (sc.sun) setSun(sc.sun.azimuth_deg, sc.sun.altitude_deg); }
  placeShadow(sc);

  // Frame the camera only on first load or when a genuinely different design is
  // opened (origin moved) — a slider re-push of the same design keeps the
  // user's current orbit/zoom.
  const o = sc.origin;
  const moved = !framedOrigin ||
    (o && (Math.abs(o.lat - framedOrigin.lat) > 1e-6 ||
           Math.abs(o.lng - framedOrigin.lng) > 1e-6));
  if (moved) {
    // Don't yank the camera while the user is flying, walking, or in the
    // cinematic flyover — those modes own the camera.
    if (!beeMode && !walkMode && !cinematic) frameCamera(frameBox());
    framedOrigin = o ? { lat: o.lat, lng: o.lng } : { lat: 0, lng: 0 };
  } else if (groundKey(lastTerrain) !== groundKey(groundWas) && !beeMode && !walkMode && !cinematic) {
    settleOrbitOnGround(groundWas);   // the terrain came after the first push (V3.04)
  }
  // Re-place the bee's flower beacons against the freshly-built scene.
  if (beeMode) rebuildBeacons();
  // Refresh walk obstacles (plants grow/shift with year & season).
  if (walkMode) buildWalkObstacles();
  // The animals' obstacles are rebuilt ALWAYS, not only while walking: the
  // wildlife flies in the orbit view too, and that is where you watch it
  // (V2.46).
  if (typeof buildCritterObstacles === 'function') buildCritterObstacles();

  document.getElementById('hud').innerHTML = hudText(sc);   // 01-core.js
};

window.permaSetSun = function (azDeg, altDeg) {
  setSun(azDeg, altDeg);
  if (lastSceneObj && !sceneNight) placeShadow(lastSceneObj);
};
// The light for the sun just placed, and the shadow map over the yard
// (01e-light.js, V3.53), else 01-core.js's square over the stage.
function placeShadow(sc, moved) {
  if (typeof relight === 'function') relight();
  if (typeof fitShadowToYard === 'function' && fitShadowToYard(sc, moved)) return;
  const v = sun.position.clone().sub(sun.target.position).normalize();
  sun.target.position.set(0, 0, 0);
  sun.position.copy(v).multiplyScalar(300);
  fitShadow(sc.bounds);
  if (typeof shadowFine === 'function') { const c = sun.shadow.camera; shadowFine(c.right - c.left, c.far - c.near); }
}

// Detail / quality knob (V1.94): 0 Stylised · 1 Balanced · 2 Lifelike. Lets the
// other's bodies go (their density AND, at level 0, their whole construction
// depend on it) and builds the current scene again, at once: for a test, a probe
// and a still. The app's window asks for one with permaOfferQuality (28l-detail.js).
// Build-time only — per-frame cost is unchanged.
window.permaSetQuality = function (level) {
  const q = Math.max(0, Math.min(2, level | 0));
  if (q === DETAIL.now && q === DETAIL.wanted) return;
  DETAIL.now = DETAIL.wanted = q;                  // 04-quality.js
  bodiesLetGo(new Set([q]));
  if (lastSceneObj) permaSetScene(lastSceneObj);   // same origin → camera stays put
};

// Legacy hook: scene3d.placed_plants_3d_state records carry lat/lng — project
// them with the cosLat metric about the last scene origin.
window.permaSetPlants = function (records) {
  if (!designGroup || !lastOrigin) return;
  const mPerDegLat = 111320.0;
  const cosLat = Math.max(1e-9, Math.cos(lastOrigin.lat * Math.PI / 180));
  const plants = (records || []).map(r => ({
    x: (r.lng - lastOrigin.lng) * mPerDegLat * cosLat,
    y: (r.lat - lastOrigin.lat) * mPerDegLat,
    plant_id: r.plant_id,
    height_m: r.height_m, canopy_m: r.canopy_m,
    plant_type: r.plant_type, foliage_type: r.foliage_type,
    scale_factor: r.scale_factor, spread_factor: r.spread_factor,
    spread_rate: r.spread_rate, patch: r.patch,
    color: r.color, opacity: r.presence_opacity,
    flower_color: r.flower_color, flower_form: r.flower_form,
    bloom_start: r.bloom_start, bloom_end: r.bloom_end,
  }));
  buildPlants(designGroup, plants, lastMonth, lastYear, lastTerrain);
};


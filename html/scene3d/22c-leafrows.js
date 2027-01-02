// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── What a species' leafy branch end is like (V4.64, F369) ──────────────────
//
// The numbers 22d-woodysprays.js builds a branch end from. The leaf's length,
// its outline's name and whether leaves stand in pairs are the catalogue's
// (`drawn.leaf_m`, `leaf_shape`, `arrangement`); all else here was read off
// photographs of the species (docs/plans/V4.64-leaves-at-their-true-size.md
// says which), or for a species nobody has read, is its genus's or its leaf
// shape's row. Those last are estimates and only as good as that (P9).
//
// A row, lengths of the leaf in shares of the leaf's length unless said:
//
//   gap      metres from one leaf's node to the next along a shoot
//   side     metres from one side shoot to the next; `angle` how far out it goes (radians)
//   aspect   how wide a branch end is, as a share of how long
//   ranks    2 where alternate leaves stand to two sides, 0 where they go round
//   flat     how far the leaves of a shoot twist into one plane to the light, 0 to 1
//   lean     how far a leaf stands off its shoot (radians)
//   weight   how much a grown leaf hangs; `light` how firmly its face turns to the sky, `stray` how far each goes its own way
//   flip     the share of leaves that show their under side; `fore` how far they stand before their twig
//   stalk    its stalk; `stalkCol` that, `ribCol` a divided leaf's midrib
//   spur     leaves in a tuft on a short spur of old wood, one each `spurGap` metres
//   leaf     the blade: `wide`, widest at `peak`, `foot`/`base` and `tip` how it closes
//            (15j-byhand.js handOutline), `point` a drawn-out tip, `teeth` a side from
//            `from` up it and how deep they `bite`, `twice` toothed, or a `shape` drawn by hand;
//            `skew` how much lower one side of its foot sits than the other (an elm's);
//            how it lies: `droop`, `fold` along its midrib, `cup`, `wave` at its margin;
//            its veins: `vein` pinnate, arc (curving to the tip), par (along it) or palm (a main vein to each lobe
//            from the foot, `lobe` radians off the midrib, or two of them, each with side veins of its own), how many side veins
//            to its length (`veins`), how pale (`pale`) and how much of that its side veins have beside its midrib
//            (`fine`, three quarters; a willow's hardly show), and how the blade lies between them: `quilt`, raised in
//            pads, or `sunk`, smooth but for a fine groove along each. `ruled` is how steeply it is cut into strips
//            from midrib to margin (a deep lobe needs it steep; a point of a `shape` may say its own), `other` a second outline some leaves have: [it, their share]
//   parts    a divided leaf: pairs of leaflets [how far up, how far out, size], how long
//            one is (`len`), where the last sits (`end`), and how far they `hang` from there by their own weight (none: they lie as the leaf lies)
//   back     what the under side's colour is, as so many times the upper's: red, green, blue;
//            `round`, how far its leaves face all ways, so that a branch end shows as many faces from behind as from before
//   tint     the same of the whole leaf against the catalogue's colour, where its photographs were measured
//            (six to eleven each); else 22f-spraylook.js sprigTint's rule
//   gloss    how much of the sky and the sun its face gives back, 0 to 1
//   through  the share of the light behind a leaf that comes through it: less where it is thick or woolly
//   twig     this year's (`col`) and last year's (`old`) colour, how thick (`r`, metres), how crooked;
//            read off fifteen photographs of bare twigs: nearly grey, blue six to nine tenths of red (ours were four);
//            `green` this year's while its leaves are on, where that is another
//   bud      a winter bud: `len` and `wid` in metres, `lean` how far off its twig (none: pressed to it), `end` [len, wid] of the one at a
//            shoot's tip, where leaves stand in pairs and it is much the largest (a buckeye's)
//   new      a leaf's colour as it opens, where it is not simply a paler green: most at the shoots' tips
//   early    how far out they already are in the month it comes into leaf, 0 to 1, where it flowers among them (none: the season's own share);
//            `late` true where it flowers before them: its crown is bare twigs still in that month
//   bare     how far up a side shoot its first leaf is, a share of it: a seventh, or more where leaves crowd its end;
//            `tuft` where they are only there, and none on last year's wood between two side shoots
//   turns    how far its leaves are ahead of each other in turning: 1.15 where none is said, most of them part of the way at once; at 3 one is
//            green yet and the next has done (V5.46)
//   aged     [the share of the older leaves that are last year's, going over, the colour they go]
//   winter   an evergreen's, in the cold: what its green is then multiplied by, and `hang`, how much a leaf weighs

// Half a lobed leaf's outline, foot to tip: [across, along].
const _LR_MAPLE = [[0.012, 0], [0.10, 0.03], [0.19, 0.09], [0.27, 0.18], [0.335, 0.27], [0.40, 0.34], [0.392, 0.375], [0.47, 0.45],
                   [0.458, 0.485], [0.545, 0.635], [0.45, 0.603], [0.40, 0.588], [0.33, 0.585], [0.29, 0.568], [0.215, 0.553], [0.228, 0.63],
                   [0.285, 0.695], [0.232, 0.705], [0.222, 0.765], [0.225, 0.8], [0.155, 0.82], [0.11, 0.9], [0.045, 0.965], [0.002, 1]];
const _LR_MOOSE = [[0.012, 0], [0.13, 0.02], [0.24, 0.10], [0.32, 0.20], [0.36, 0.27], [0.352, 0.30], [0.40, 0.37], [0.392, 0.40], [0.425, 0.47],
                   [0.41, 0.50], [0.425, 0.60], [0.375, 0.61], [0.33, 0.63], [0.29, 0.635], [0.28, 0.69], [0.262, 0.70], [0.245, 0.77], [0.218, 0.78],
                   [0.18, 0.85], [0.15, 0.86], [0.09, 0.93], [0.002, 1]];
const _LR_CURRANT = [[0.012, 0], [0.14, -0.035], [0.27, 0.0], [0.37, 0.08], [0.45, 0.17], [0.44, 0.205], [0.50, 0.26], [0.475, 0.31], [0.43, 0.345],
                     [0.40, 0.36], [0.455, 0.42], [0.50, 0.51], [0.475, 0.54], [0.485, 0.61], [0.43, 0.63], [0.40, 0.69], [0.33, 0.68], [0.27, 0.655],
                     [0.235, 0.665], [0.262, 0.74], [0.232, 0.775], [0.225, 0.84], [0.16, 0.87], [0.13, 0.93], [0.06, 0.96], [0.002, 1]];
const _LR_OAK = [[0.012, 0], [0.04, 0.05], [0.12, 0.14], [0.16, 0.20], [0.12, 0.24], [0.13, 0.29], [0.24, 0.36], [0.24, 0.41], [0.13, 0.45], [0.10, 0.49],
                 [0.24, 0.54], [0.345, 0.62], [0.35, 0.68], [0.31, 0.71], [0.33, 0.77], [0.29, 0.83], [0.25, 0.85], [0.23, 0.91], [0.14, 0.93], [0.10, 0.985], [0.002, 1]];

// Bur Oak (V5.02): a broad scalloped fan over a waist cut nearly to the midrib, two long lower arms and a narrow foot (56307945,
// 2757702); and four pairs of round lobes, the bays half way in (219256496, 230267712). An arm that goes straight out says where
// on the midrib its strip starts (the third number), or the bay beside it is filled.
const _LR_BUR = [[0.012, 0], [0.025, 0.06], [0.045, 0.12], [0.08, 0.185], [0.145, 0.24], [0.155, 0.265], [0.10, 0.285], [0.085, 0.305, 0.27], [0.17, 0.315, 0.28],
                 [0.29, 0.342, 0.285], [0.335, 0.382, 0.30], [0.31, 0.425, 0.33], [0.20, 0.42, 0.36], [0.07, 0.42, 0.385], [0.042, 0.45, 0.42], [0.04, 0.50, 0.47],
                 [0.055, 0.535, 0.50], [0.15, 0.555, 0.505], [0.27, 0.588, 0.51], [0.355, 0.635, 0.515], [0.38, 0.69, 0.52], [0.345, 0.735, 0.53], [0.27, 0.735, 0.54],
                 [0.25, 0.76, 0.55], [0.315, 0.81, 0.555], [0.315, 0.855, 0.57], [0.26, 0.88, 0.60], [0.19, 0.865, 0.66], [0.172, 0.89, 0.70], [0.205, 0.94, 0.73],
                 [0.17, 0.975, 0.78], [0.11, 0.955, 0.84], [0.085, 0.965, 0.88], [0.07, 0.995, 0.92], [0.002, 1]];
const _LR_BUR_FOUR = [[0.012, 0], [0.03, 0.07], [0.055, 0.14], [0.11, 0.20], [0.155, 0.245], [0.14, 0.277], [0.075, 0.283], [0.06, 0.31], [0.13, 0.36], [0.225, 0.42],
                      [0.27, 0.465], [0.25, 0.505], [0.16, 0.50], [0.095, 0.50], [0.088, 0.53], [0.17, 0.58], [0.285, 0.645], [0.36, 0.715], [0.35, 0.765], [0.27, 0.77],
                      [0.18, 0.745], [0.155, 0.765], [0.215, 0.825], [0.265, 0.885], [0.24, 0.93], [0.17, 0.915], [0.108, 0.90], [0.095, 0.92], [0.115, 0.965],
                      [0.075, 0.995], [0.002, 1]];

// Such an outline from its smooth pieces, each ending at a lobe's tip or the
// bottom of a bay, with teeth along it: one each `pitch`, `bite` deep, every one
// leaning to the tip of the lobe it is on.
function _lrLobed(pieces, pitch, bite) {
  const out = [];
  pieces.forEach((pts, i) => {
    const far = (q) => Math.hypot(q[0], q[1]), onward = far(pts[pts.length - 1]) > far(pts[0]), at = [0];
    for (let j = 1; j < pts.length; j++) at.push(at[j - 1] + Math.hypot(pts[j][0] - pts[j - 1][0], pts[j][1] - pts[j - 1][1]));
    const long = at[at.length - 1], from = i ? 0 : Math.min(0.32, long * 0.4), n = Math.max(1, Math.round((long - from) / pitch));
    const spot = (s, dx) => {
      let j = 1;
      while (j < at.length - 1 && at[j] < s) j++;
      const a = pts[j - 1], b = pts[j], k = (s - at[j - 1]) / (at[j] - at[j - 1] || 1), l = at[j] - at[j - 1] || 1;
      const nx = (b[1] - a[1]) / l, ny = -(b[0] - a[0]) / l;                     // outward: the outline runs up its right side
      out.push([Math.max(0.002, a[0] + (b[0] - a[0]) * k + nx * dx), a[1] + (b[1] - a[1]) * k + ny * dx]);
    };
    if (!i) for (let j = 0; at[j] < from; j++) out.push(pts[j]);
    for (let k = 0; k < n; k++) {
      const s = from + (long - from) * k / n, step = (long - from) / n, deep = bite * [0.62, 0.36, 0.5][(k + i) % 3];       // (no two alike)
      if (onward) { spot(s, -deep); if (k < n - 1) spot(s + 0.8 * step, deep); }
      else { if (k) spot(s + 0.2 * step, deep); spot(s + 0.98 * step, -deep); }
    }
    out.push(pts[pts.length - 1]);
  });
  return out;
}
// Highbush cranberry: three deep lobes 46 degrees apart, the middle one straight-sided, few coarse teeth (86398322, 392941535).
const _LR_OPULUS = _lrLobed([
  [[0.01, -0.003], [0.11, -0.022], [0.22, -0.005], [0.365, 0.08], [0.47, 0.2], [0.545, 0.36], [0.585, 0.48], [0.61, 0.58]],
  [[0.61, 0.58], [0.5, 0.5], [0.4, 0.455], [0.3, 0.42], [0.225, 0.39]],
  [[0.225, 0.39], [0.2, 0.43], [0.205, 0.52], [0.226, 0.61], [0.232, 0.69], [0.205, 0.77], [0.14, 0.825], [0.09, 0.885], [0.04, 0.95], [0.002, 1]]], 0.13, 0.035);
// Low-bush cranberry: broader than long, its three lobes shallow, sharply toothed (134102149); and with none, below a flower (510640660).
const _LR_EDULE = _lrLobed([
  [[0.01, -0.004], [0.13, -0.04], [0.26, -0.04], [0.38, 0.03], [0.47, 0.13], [0.54, 0.25], [0.58, 0.37], [0.585, 0.49], [0.555, 0.62], [0.505, 0.75]],
  [[0.505, 0.75], [0.4, 0.66], [0.3, 0.595], [0.205, 0.535]],
  [[0.205, 0.535], [0.205, 0.61], [0.205, 0.7], [0.18, 0.79], [0.13, 0.87], [0.065, 0.945], [0.002, 1]]], 0.1, 0.055);
// The currants (V4.72), each off its own photograph. Every one has a heart-shaped foot and veins that leave from it.
// Wild Black: three sharp lobes cut half way, two small ones below, coarse teeth (663101311, 348404254).
const _LR_AMERICANUM = _lrLobed([
  [[0.012, 0], [0.08, -0.06], [0.2, -0.1], [0.34, -0.07], [0.49, 0.03]], [[0.49, 0.03], [0.43, 0.1], [0.385, 0.155]],
  [[0.385, 0.155], [0.49, 0.225], [0.575, 0.35], [0.62, 0.48], [0.645, 0.63]], [[0.645, 0.63], [0.53, 0.595], [0.42, 0.56], [0.31, 0.52], [0.235, 0.49]],
  [[0.235, 0.49], [0.268, 0.57], [0.285, 0.67], [0.25, 0.77], [0.17, 0.87], [0.08, 0.95], [0.002, 1]]], 0.095, 0.05);
// Bristly Black: five narrow lobes cut nearly to the foot, each cut again (723397809, 409488652).
const _LR_LACUSTRE = _lrLobed([
  [[0.012, 0], [0.07, -0.08], [0.18, -0.14], [0.33, -0.15], [0.5, -0.08]], [[0.5, -0.08], [0.39, 0.0], [0.28, 0.05], [0.185, 0.08]],
  [[0.185, 0.08], [0.33, 0.15], [0.49, 0.24], [0.6, 0.36], [0.66, 0.51]], [[0.66, 0.51], [0.53, 0.5], [0.41, 0.47], [0.29, 0.42], [0.19, 0.37], [0.13, 0.33]],
  [[0.13, 0.33], [0.155, 0.42], [0.215, 0.52], [0.265, 0.62], [0.25, 0.73], [0.185, 0.84], [0.09, 0.94], [0.002, 1]]], 0.11, 0.085);
// Wild Red: nearly round, three broad shallow lobes, short blunt teeth (106762265, 384654737).
const _LR_TRISTE = _lrLobed([
  [[0.012, 0], [0.07, -0.09], [0.19, -0.13], [0.33, -0.09], [0.45, 0.01], [0.52, 0.14], [0.565, 0.28], [0.575, 0.42], [0.56, 0.54]],
  [[0.56, 0.54], [0.47, 0.57], [0.385, 0.6]], [[0.385, 0.6], [0.36, 0.7], [0.28, 0.81], [0.16, 0.91], [0.002, 1]]], 0.085, 0.035);
// Littleleaf Linden (V5.39): a heart as broad as it is long, run out to a slender point, fine sharp teeth (9945616, 9947139).
const _LR_LINDEN = _lrLobed([
  [[0.012, 0], [0.07, -0.05], [0.17, -0.085], [0.29, -0.07], [0.39, -0.01], [0.455, 0.08], [0.49, 0.2], [0.485, 0.33], [0.445, 0.46], [0.375, 0.59], [0.285, 0.7],
   [0.185, 0.795], [0.1, 0.865], [0.05, 0.92], [0.002, 1]]], 0.075, 0.03);
// Amur Maple (V5.46): two short lobes that point out from low down and a middle one twice as long, run to a slender point, its teeth
// coarse and no two alike (754838289, three pressed on a table; 512107440).
const _LR_GINNALA = _lrLobed([
  [[0.012, 0], [0.09, -0.012], [0.19, 0.005], [0.285, 0.065], [0.35, 0.13], [0.385, 0.205]], [[0.385, 0.205], [0.27, 0.195], [0.145, 0.222]],
  [[0.145, 0.222], [0.185, 0.33], [0.222, 0.45], [0.228, 0.55], [0.195, 0.66], [0.135, 0.77], [0.072, 0.87], [0.032, 0.94], [0.002, 1]]], 0.085, 0.042);
// Northern Black: broader than long, three shallow pointed lobes, sharp uneven teeth (286793047, 291027407).
const _LR_HUDSON = _lrLobed([
  [[0.012, 0], [0.07, -0.1], [0.2, -0.14], [0.35, -0.09], [0.47, 0.02], [0.54, 0.16], [0.6, 0.32], [0.63, 0.47], [0.625, 0.61]],
  [[0.625, 0.61], [0.5, 0.59], [0.39, 0.58], [0.3, 0.565]], [[0.3, 0.565], [0.315, 0.66], [0.275, 0.76], [0.19, 0.87], [0.085, 0.955], [0.002, 1]]], 0.08, 0.05);
// Skunk: five pointed lobes, a maple's leaf made small (378557171, 503125913).
const _LR_SKUNK = _lrLobed([
  [[0.012, 0], [0.06, -0.1], [0.17, -0.17], [0.31, -0.17], [0.49, -0.09]], [[0.49, -0.09], [0.4, -0.01], [0.315, 0.06]],
  [[0.315, 0.06], [0.45, 0.14], [0.565, 0.27], [0.63, 0.42], [0.665, 0.58]], [[0.665, 0.58], [0.54, 0.55], [0.42, 0.51], [0.3, 0.47], [0.215, 0.44]],
  [[0.215, 0.44], [0.255, 0.54], [0.275, 0.65], [0.24, 0.76], [0.165, 0.87], [0.075, 0.955], [0.002, 1]]], 0.085, 0.055);
// Wild Gooseberry: small, its lobes fans with a few deep blunt teeth (703047920, 375391623).
const _LR_GOOSEBERRY = _lrLobed([
  [[0.012, 0], [0.08, -0.03], [0.2, -0.02], [0.33, 0.05], [0.46, 0.15]], [[0.46, 0.15], [0.4, 0.195], [0.335, 0.215]],
  [[0.335, 0.215], [0.45, 0.29], [0.53, 0.4], [0.56, 0.52], [0.53, 0.65]], [[0.53, 0.65], [0.43, 0.61], [0.33, 0.57], [0.24, 0.53]],
  [[0.24, 0.53], [0.28, 0.62], [0.31, 0.73], [0.29, 0.84], [0.2, 0.93], [0.1, 0.975], [0.002, 1]]], 0.14, 0.085);
const _LR_EDULE_PLAIN = _lrLobed([
  [[0.01, -0.003], [0.12, -0.03], [0.25, 0], [0.32, 0.08], [0.36, 0.2], [0.37, 0.33], [0.352, 0.46], [0.31, 0.6], [0.24, 0.74], [0.15, 0.865], [0.06, 0.955], [0.002, 1]]], 0.1, 0.045);
// Douglas Maple (V5.17): three pointed lobes and a small one under each of the outer two, cut less than half way, every edge
// sharply and unevenly toothed (386051182, 395087984, 175475493).
const _LR_GLABRUM = _lrLobed([
  [[0.012, 0], [0.1, -0.05], [0.22, -0.07], [0.36, -0.01], [0.47, 0.08]], [[0.47, 0.08], [0.41, 0.15], [0.36, 0.2]],
  [[0.36, 0.2], [0.46, 0.3], [0.53, 0.42], [0.56, 0.56], [0.555, 0.66]], [[0.555, 0.66], [0.46, 0.62], [0.36, 0.58], [0.26, 0.55], [0.2, 0.53]],
  [[0.2, 0.53], [0.235, 0.62], [0.24, 0.7], [0.2, 0.8], [0.13, 0.9], [0.06, 0.965], [0.002, 1]]], 0.09, 0.055);
// The Golden Currant's (V5.19): three lobes over a wedge of a foot (716894826, 541032424, 282534719).
const _LR_AUREUM = [[0.015, 0], [0.06, 0.10], [0.16, 0.24], [0.28, 0.38], [0.40, 0.50], [0.47, 0.60], [0.43, 0.655], [0.44, 0.72], [0.36, 0.735], [0.26, 0.70], [0.175, 0.66],
                   [0.20, 0.75], [0.255, 0.86], [0.19, 0.90], [0.13, 0.93], [0.085, 0.985], [0.002, 1]];
// Big Sagebrush (V5.19): a wedge from a narrow foot, three blunt teeth across its end (156525749, 193673520).
const _LR_TRIDENTATA = [[0.018, 0], [0.024, 0.2], [0.04, 0.4], [0.068, 0.58], [0.104, 0.72], [0.142, 0.84], [0.158, 0.91], [0.142, 0.95], [0.108, 0.92], [0.07, 0.83],
                        [0.06, 0.86], [0.057, 0.94], [0.036, 0.985], [0.002, 1]];
// A leaflet of the Wild Clematis's (V5.19): two or three coarse teeth a side, a long tip (385506969, 707780611).
const _LR_VIRGINS = [[0.012, 0], [0.1, 0], [0.185, 0.05], [0.235, 0.13], [0.255, 0.23], [0.3, 0.335], [0.23, 0.355], [0.205, 0.43], [0.235, 0.54], [0.165, 0.555],
                     [0.125, 0.65], [0.095, 0.76], [0.055, 0.87], [0.02, 0.955], [0.002, 1]];
// A leaflet of the Manitoba Maple's: a wedge to its widest, three or four coarse teeth above it, a long tip (426551311, 486113480).
const _LR_NEGUNDO = [[0.012, 0], [0.10, 0.03], [0.19, 0.11], [0.26, 0.22], [0.295, 0.33], [0.305, 0.43], [0.245, 0.48], [0.25, 0.57], [0.245, 0.65],
                     [0.165, 0.71], [0.14, 0.81], [0.075, 0.89], [0.03, 0.96], [0.002, 1]];

// The Plains Cottonwood's: a triangle as broad as it is long, cut straight across its foot, coarse round teeth, a long tip (281695816).
const _LR_DELTOIDES = _lrLobed([
  [[0.012, 0], [0.15, -0.02], [0.32, -0.005], [0.45, 0.05], [0.515, 0.15], [0.515, 0.26], [0.465, 0.4], [0.375, 0.54], [0.265, 0.67], [0.165, 0.77], [0.09, 0.855], [0.04, 0.94], [0.002, 1]]], 0.1, 0.03);
// V5.18. The Thimbleberry's: broader than it is long, a broad pointed lobe between two more, two blunt ones swept back on either
// side of a narrow notch, every edge cut into small sharp teeth (706338737, read off a grid laid over it).
const _LR_THIMBLE = _lrLobed([
  [[0.012, 0], [0.012, -0.1], [0.028, -0.185], [0.1, -0.235], [0.17, -0.255], [0.28, -0.24], [0.4, -0.215], [0.5, -0.17], [0.59, -0.13]],
  [[0.59, -0.13], [0.545, -0.065], [0.49, -0.005], [0.445, 0.045]], [[0.445, 0.045], [0.5, 0.09], [0.545, 0.17], [0.565, 0.27], [0.572, 0.38], [0.588, 0.495]],
  [[0.588, 0.495], [0.5, 0.475], [0.4, 0.455], [0.32, 0.45], [0.27, 0.452]],
  [[0.27, 0.452], [0.272, 0.54], [0.25, 0.63], [0.18, 0.7], [0.112, 0.785], [0.055, 0.885], [0.022, 0.955], [0.002, 1]]], 0.058, 0.036);
// And one of its broader leaves, its bays shallow and its feet all but meeting (14115563).
const _LR_THIMBLE_BROAD = _lrLobed([
  [[0.012, 0], [0.014, -0.14], [0.05, -0.29], [0.16, -0.345], [0.29, -0.36], [0.42, -0.315], [0.55, -0.26], [0.665, -0.165]],
  [[0.665, -0.165], [0.615, -0.09], [0.572, -0.01]], [[0.572, -0.01], [0.615, 0.08], [0.643, 0.2], [0.663, 0.34], [0.68, 0.45], [0.672, 0.595]],
  [[0.672, 0.595], [0.55, 0.535], [0.42, 0.51], [0.315, 0.485]],
  [[0.315, 0.485], [0.292, 0.565], [0.25, 0.64], [0.155, 0.725], [0.075, 0.8], [0.03, 0.85], [0.002, 0.885]]], 0.058, 0.034);
// The Fragrant Sumac's three leaflets, each a fan with a narrow foot and a few round lobes, the outer two square to the middle one
// and three fifths of it (310253516, on a grid). They meet at one point, and are one outline: the third number pins the outer
// one's strips to the foot, or the bay between them would be filled.
const _LR_SUMAC = [[0.012, 0], [0.05, -0.035, 0], [0.14, -0.105, 0], [0.235, -0.15, 0], [0.325, -0.155, 0], [0.385, -0.115, 0], [0.45, -0.135, 0.002], [0.535, -0.105, 0.002], [0.588, -0.035, 0.002],
                   [0.6, 0.045, 0.003], [0.57, 0.12, 0.003], [0.505, 0.15, 0.003], [0.465, 0.225, 0.003], [0.38, 0.28, 0.004], [0.28, 0.275, 0.004], [0.18, 0.215, 0.005], [0.09, 0.125, 0.006], [0.03, 0.05, 0.008],
                   [0.022, 0.07, 0.03], [0.04, 0.13, 0.08], [0.066, 0.2, 0.13], [0.1, 0.28, 0.19], [0.15, 0.35, 0.24], [0.225, 0.425, 0.28], [0.3, 0.5, 0.32], [0.334, 0.57, 0.36], [0.332, 0.65, 0.42], [0.31, 0.72, 0.47],
                   [0.255, 0.77, 0.52], [0.19, 0.765, 0.57], [0.137, 0.725, 0.61], [0.15, 0.8, 0.66], [0.158, 0.865, 0.72], [0.125, 0.905, 0.78], [0.085, 0.895, 0.83], [0.07, 0.95, 0.88], [0.03, 0.99, 0.94], [0.002, 1]];
// A leaflet of the Creeping Oregon Grape: a blunt egg with a square foot, and seven shallow scallops a side, each ending in a small
// spine that points out and on (239252107, 141256123; larger and fewer in 329357419).
const _LR_HOLLY = (function () {
  const at = [[0, 0.012], [0.02, 0.13], [0.06, 0.225], [0.13, 0.29], [0.25, 0.325], [0.38, 0.33], [0.52, 0.315], [0.66, 0.275], [0.79, 0.205], [0.89, 0.13], [0.96, 0.065], [1, 0.002]], out = [[0.012, 0], [0.13, 0.012]];
  const wide = (y) => { let i = 1; while (i < at.length - 1 && at[i][0] < y) i++; const a = at[i - 1], b = at[i]; return a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]); };
  for (const y of [0.075, 0.19, 0.32, 0.46, 0.6, 0.735, 0.865]) {
    out.push([wide(y - 0.05) - 0.014, y - 0.05], [wide(y - 0.014) - 0.002, y - 0.014], [wide(y) + 0.026, y + 0.014], [wide(y + 0.02) - 0.012, y + 0.02]);
  }
  out.push([0.075, 0.95], [0.022, 0.975], [0.002, 1]);
  return out;
})();

const LEAF_BASE = {
  gap: 0.018, side: 0.055, angle: 0.8, aspect: 0.74, ranks: 0, flat: 0.5, lean: 0.95, weight: 0.5, light: 1, stray: 0.8, flip: 0.1, climb: 0.3, stalk: 0.2,
  leaf: { wide: 0.5, peak: 0.42, foot: 0.05, tip: 0.85, base: 0.75, point: 0, teeth: 0, bite: 0, droop: 0.45, fold: 0.24, cup: 0.12, rise: 0.12,
          wave: 0, vein: 'pinnate', veins: 7, pale: 0.35, quilt: 0.2 },
  twig: { col: '#7c6656', old: '#6f665c', r: 0.0013, zig: 0.016 },
  bud: { len: 0.005, wid: 0.0024, col: '#6a3d2a', lean: 0.6 },
  back: [1.4, 1.35, 1.6], gloss: 0.35, through: 0.5, fore: 0.5,
};
function _lrOver(base, over) {
  const out = Object.assign({}, base, over);
  for (const k of ['leaf', 'twig', 'bud']) out[k] = Object.assign({}, base[k], over && over[k]);
  return out;
}

// By the outline's name alone.
const LEAF_BY_SHAPE = {
  ovate: { leaf: { wide: 0.62, peak: 0.34, foot: 0.12, tip: 0.95, point: 0.05 } },
  obovate: { leaf: { wide: 0.6, peak: 0.6, tip: 0.5 } },
  elliptic: { leaf: { wide: 0.45, peak: 0.5, tip: 0.8 } },
  orbicular: { stalk: 0.4, leaf: { wide: 0.92, peak: 0.46, foot: 0.16, tip: 0.5, base: 0.6 } },
  cordate: { stalk: 0.45, leaf: { wide: 0.8, peak: 0.3, foot: 0.3, tip: 0.8, base: 0.5 } },
  lanceolate: { gap: 0.016, stalk: 0.1, leaf: { wide: 0.26, peak: 0.36, tip: 1.05, point: 0.06, veins: 10 } },
  spatulate: { gap: 0.012, leaf: { wide: 0.36, peak: 0.7, tip: 0.5, veins: 4 } },
  linear: { gap: 0.008, stalk: 0.02, aspect: 0.6, leaf: { wide: 0.08, peak: 0.45, tip: 0.8, vein: 'par', veins: 3, fold: 0.15 } },
  lobed: { stalk: 0.35, leaf: { shape: _LR_MOOSE, vein: 'palm', veins: 5, quilt: 0.3 } },
  palmately_lobed: { stalk: 0.5, leaf: { shape: _LR_CURRANT, vein: 'palm', veins: 5, quilt: 0.3 } },
  trifoliate: { gap: 0.04, stalk: 0.3, parts: { pairs: [[0.5, 1.2, 0.88]], len: 0.5, end: 0.6 }, leaf: { wide: 0.62, peak: 0.4, tip: 0.9 } },
  compound_pinnate: { gap: 0.03, stalk: 0.2, parts: { pairs: [[0.3, 1.2, 0.82], [0.53, 1.15, 0.95], [0.76, 1.05, 1]], len: 0.36, end: 0.94 },
                      leaf: { wide: 0.5, peak: 0.5, tip: 0.7 } },
};
LEAF_BY_SHAPE.ternate = LEAF_BY_SHAPE.compound_palmate = LEAF_BY_SHAPE.trifoliate;
LEAF_BY_SHAPE.bipinnate = LEAF_BY_SHAPE.pinnatifid = LEAF_BY_SHAPE.compound_pinnate;

// By genus, laid over the shape's.
const LEAF_BY_GENUS = {
  rosa: { gap: 0.019, side: 0.055, stalk: 0.22, weight: 0.45, flat: 0.65, gloss: 0.22, back: [1.45, 1.35, 1.75], stalkCol: '#8f6a4c', ribCol: '#94654e',
          leaf: { wide: 0.62, peak: 0.55, tip: 0.55, foot: 0.06, teeth: 9, bite: 0.03, from: 0.2, veins: 7, pale: 0.28, droop: 0.3, fold: 0.3 },
          twig: { col: '#824640', old: '#7d5d54', r: 0.0015 }, bud: { len: 0.004, wid: 0.0026, col: '#8f3a34' } },
  ribes: { gap: 0.017, side: 0.06, stalk: 0.6, weight: 0.5, spur: 4, spurGap: 0.026, flat: 0.7, gloss: 0.28, back: [1.45, 1.4, 1.6],
           twig: { col: '#978672', old: '#7d7468', r: 0.0012 }, bud: { len: 0.006, wid: 0.0024, col: '#9a7a52' }, leaf: { pale: 0.34, quilt: 0.06, sunk: 0.15, net: 0.6, droop: 0.4, ruled: 0.92, vein: 'palm', lobe: [0.8, 1.55], veins: 7 } },
  salix: { gap: 0.0115, side: 0.058, angle: 0.6, aspect: 0.6, stalk: 0.09, weight: 0.4, back: [1.9, 1.8, 2.6], twig: { col: '#8a7458', old: '#77695a', r: 0.0013 },
           bud: { len: 0.006, wid: 0.0024, col: '#8a5a34', lean: 0.12 } },
  populus: { gap: 0.025, side: 0.085, stalk: 0.6, weight: 1.05, light: 0.7, stray: 1.2, spur: 5, spurGap: 0.038, back: [1.6, 1.5, 1.9], gloss: 0.5, flip: 0.16,
             twig: { col: '#8b7a6c', old: '#87827a', r: 0.0019 }, bud: { len: 0.011, wid: 0.004, col: '#8a4a2a', lean: 0.35 } },
  betula: { gap: 0.024, side: 0.055, angle: 0.75, stalk: 0.32, weight: 1.05, light: 0.7, stray: 1.3, spur: 3, spurGap: 0.027, gloss: 0.38, back: [1.4, 1.32, 1.45],
            leaf: { teeth: 12, bite: 0.035, twice: true, from: 0.12, veins: 7, quilt: 0.25 }, twig: { col: '#62443c', old: '#574641', r: 0.001 },
            bud: { len: 0.0065, wid: 0.0026, col: '#7a5236', lean: 0.5 } },
  alnus: { gap: 0.026, side: 0.075, stalk: 0.22, weight: 0.6, ranks: 0, gloss: 0.4, back: [1.35, 1.35, 1.45],
           leaf: { wide: 0.68, peak: 0.42, teeth: 15, bite: 0.03, twice: true, veins: 9, quilt: 0.1, sunk: 0.2, wave: 0.03, tip: 0.7, point: 0.04 },
           twig: { col: '#806556', old: '#726862', r: 0.0016 }, bud: { len: 0.008, wid: 0.0034, col: '#7a3a3a', lean: 0.5 } },
  prunus: { gap: 0.02, side: 0.065, stalk: 0.17, weight: 0.8, gloss: 0.5, stalkCol: '#8a5a40', twig: { col: '#744f47', old: '#6c5c57', r: 0.0013 },
            leaf: { teeth: 20, bite: 0.012, veins: 9, quilt: 0.08 }, bud: { len: 0.005, wid: 0.0026, col: '#6a3f2c', lean: 0.6 } },
  // An apple's (V5.21) in tufts on short spurs along old wood, on woolly stalks; a pear's shine, on long slim ones that let them
  // hang and turn (212675006, 130442744; 438245940).
  malus: { gap: 0.022, side: 0.072, stalk: 0.32, weight: 0.65, light: 0.7, stray: 1.1, spur: 5, spurGap: 0.05, gloss: 0.3, back: [1.5, 1.45, 1.7], stalkCol: '#8f9468', twig: { col: '#7a5b4e', old: '#75685f', r: 0.0015 },
           bud: { len: 0.006, wid: 0.0036, col: '#7a5648' } },
  pyrus: { gap: 0.02, side: 0.07, stalk: 0.55, weight: 0.85, light: 0.7, stray: 1.1, spur: 6, spurGap: 0.045, gloss: 0.55, back: [1.3, 1.3, 1.5], stalkCol: '#93a35c', twig: { col: '#7d5f47', old: '#756a5e', r: 0.0015 },
           bud: { len: 0.007, wid: 0.0034, col: '#6a4a38', lean: 0.4 } },
  crataegus: { gap: 0.015, side: 0.052, stalk: 0.28, weight: 0.4, spur: 5, spurGap: 0.028, gloss: 0.5,
               leaf: { teeth: 11, bite: 0.055, twice: true, from: 0.22, veins: 5, quilt: 0.12, sunk: 0.22 }, twig: { col: '#7a6152', old: '#77716a', r: 0.0014 },
               bud: { len: 0.004, wid: 0.0036, col: '#7a2f26', lean: 0.8 } },
  viburnum: { gap: 0.04, side: 0.09, stalk: 0.26, weight: 0.75, gloss: 0.25, stalkCol: '#9a7a52', twig: { col: '#948574', old: '#837a70', r: 0.0017 },
              bud: { len: 0.007, wid: 0.0032, col: '#8f4a34', lean: 0.25 } },
  symphoricarpos: { gap: 0.015, side: 0.034, angle: 0.85, aspect: 0.8, stalk: 0.07, flat: 0.85, weight: 0.3, gloss: 0.15,
                    leaf: { wide: 0.74, peak: 0.45, foot: 0.08, tip: 0.6, veins: 5, droop: 0.3, fold: 0.15 }, twig: { col: '#957c62', old: '#867a6c', r: 0.0007 },
                    bud: { len: 0.0022, wid: 0.0014, col: '#8a6a4c', lean: 0.5 } },
  lonicera: { gap: 0.036, side: 0.085, stalk: 0.09, weight: 0.5, gloss: 0.42, leaf: { wide: 0.5, peak: 0.48, point: 0.06, veins: 8, quilt: 0.3 },
              twig: { col: '#977f64', old: '#867b6b', r: 0.0016 }, bud: { len: 0.009, wid: 0.0036, col: '#9a7a3c', lean: 0.3 } },
  shepherdia: { gap: 0.016, side: 0.042, stalk: 0.12, weight: 0.35, gloss: 0.2, leaf: { wide: 0.48, peak: 0.45, tip: 0.6, pale: 0.2, veins: 5 },
                back: [1.9, 1.7, 1.75], twig: { col: '#8c6f5b', old: '#7d7065', r: 0.0013 }, bud: { len: 0.0045, wid: 0.0026, col: '#9a5a32', lean: 0.3 } },
  vaccinium: { gap: 0.0075, side: 0.022, stalk: 0.05, flat: 0.8, weight: 0.25, gloss: 0.25, leaf: { wide: 0.42, peak: 0.48, tip: 0.8, veins: 5, pale: 0.25 },
               twig: { col: '#8a8a4c', old: '#7a6048', r: 0.0008 }, bud: { len: 0.0025, wid: 0.0014, col: '#a04a3a', lean: 0.2 } },
  spiraea: { gap: 0.0075, side: 0.05, stalk: 0.06, gloss: 0.2, twig: { col: '#8f7159', old: '#80695b', r: 0.0011 }, leaf: { teeth: 12, bite: 0.022, twice: true, from: 0.25, veins: 7 },
             bud: { len: 0.003, wid: 0.0018, col: '#7a5236', lean: 0.5 } },
  corylus: { least: 3.1, gap: 0.032, side: 0.085, stalk: 0.14, ranks: 2, flat: 0.8, weight: 1.05, gloss: 0.12, back: [1.35, 1.35, 1.5],
             leaf: { wide: 0.74, peak: 0.46, foot: 0.3, tip: 0.66, point: 0.13, teeth: 16, bite: 0.04, twice: true, veins: 8, quilt: 0.1, sunk: 0.22, wave: 0.03 },
             twig: { col: '#826a5a', old: '#796a60', r: 0.0014 }, bud: { len: 0.005, wid: 0.004, col: '#8a5a3c', lean: 0.8 } },
  acer: { gap: 0.05, side: 0.12, stalk: 0.5, weight: 0.8, twig: { col: '#82594f', old: '#7a6c64', r: 0.0017 }, leaf: { shape: _LR_MAPLE, vein: 'palm', veins: 5 },
          bud: { len: 0.006, wid: 0.003, col: '#8a3a32', lean: 0.3 } },
  ulmus: { gap: 0.022, side: 0.09, ranks: 2, flat: 0.9, stalk: 0.06, weight: 0.6, leaf: { wide: 0.52, peak: 0.45, foot: 0.2, point: 0.09, teeth: 16, bite: 0.035, twice: true, veins: 14, quilt: 0.12, sunk: 0.24 } },
  quercus: { gap: 0.02, side: 0.1, stalk: 0.08, weight: 0.4, gloss: 0.45, back: [1.7, 1.6, 2], leaf: { shape: _LR_OAK, vein: 'pinnate', veins: 6 } },
};

// The plants whose photographs were read for this.
const LEAF_BY_SPECIES = {
  // Pairs, held off in rosettes at the shoots' ends; five or six veins that curve on to the tip.
  'cornus sericea': { gap: 0.034, side: 0.085, angle: 0.75, aspect: 0.8, stalk: 0.17, weight: 0.85, light: 1.1, gloss: 0.32, back: [2, 1.8, 2.5], stalkCol: '#9a6048',
    leaf: { wide: 0.54, peak: 0.42, foot: 0.08, tip: 0.95, point: 0.09, droop: 0.95, fold: 0.34, cup: 0.2, vein: 'arc', veins: 5.5, pale: 0.12, quilt: 0.16, sunk: 0.2 },
    twig: { col: '#983a3a', old: '#853438', green: '#7f5038', r: 0.0015, zig: 0.01 }, bud: { len: 0.006, wid: 0.002, col: '#6a2a26', lean: 0.12 } },
  // Blunt ovals, toothed on their upper half only, at every angle on slender stalks.
  'amelanchier alnifolia': { gap: 0.015, side: 0.055, stalk: 0.36, weight: 0.35, light: 0.65, stray: 1.1, flip: 0.16, flat: 0.35, spur: 5, spurGap: 0.032, gloss: 0.42, back: [1.55, 1.5, 2],
    stalkCol: '#8f9a5c', leaf: { wide: 0.76, peak: 0.54, foot: 0.1, tip: 0.42, base: 0.7, teeth: 8, bite: 0.045, from: 0.48, droop: 0.22, fold: 0.2, veins: 9, pale: 0.42 },
    twig: { col: '#75564f', old: '#776f6a', r: 0.0012 }, bud: { len: 0.0085, wid: 0.0028, col: '#6a2f2a', lean: 0.25 }, new: '#7f8c42' },
  'viburnum opulus': { gap: 0.042, side: 0.095, stalk: 0.26, stalkCol: '#a0604a', leaf: { shape: _LR_OPULUS, ruled: 0.95, vein: 'palm', lobe: 0.8, veins: 8, pale: 0.1, quilt: 0.08, sunk: 0.16, droop: 0.5, fold: 0.18 },
    twig: { col: '#8f8172', old: '#82796f', r: 0.0018 }, bud: { len: 0.007, wid: 0.0034, col: '#8f4a34', lean: 0.18 } },
  'viburnum edule': { gap: 0.036, side: 0.085, stalk: 0.2, leaf: { shape: _LR_EDULE, other: [_LR_EDULE_PLAIN, 0.4], ruled: 0.9, vein: 'palm', lobe: 0.6, veins: 8, pale: 0.32, quilt: 0.1, sunk: 0.18, droop: 0.4 }, twig: { col: '#866c5e', old: '#80766e', r: 0.0015 } },
  // Five narrow silky fingers, in tufts all along brown shreddy twigs.
  'dasiphora fruticosa': { gap: 0.0075, side: 0.034, angle: 0.6, aspect: 0.6, stalk: 0.24, lean: 0.85, weight: 0.1, light: 0.8, flat: 0.25, flip: 0.1, spur: 6, spurGap: 0.0095, gloss: 0.12, back: [1.45, 1.4, 1.7], through: 0.28,
    stalkCol: '#8f9468', parts: { pairs: [[0.4, 1, 0.9], [0.58, 0.66, 1.05]], len: 0.62, end: 0.6, last: 1.08 }, leaf: { wide: 0.34, peak: 0.54, foot: 0.14, tip: 0.5, droop: 0.2, fold: 0.3, veins: 3, pale: 0.25, quilt: 0 },
    twig: { col: '#7f6554', old: '#6f5f54', r: 0.0006, zig: 0.022 }, bud: { len: 0.003, wid: 0.0016, col: '#8a6a4a', lean: 0.3 } },
  'rosa woodsii': { parts: { pairs: [[0.28, 1.25, 0.8], [0.52, 1.2, 0.94], [0.76, 1.1, 1]], len: 0.38, end: 0.94 }, twig: { col: '#7e423e', old: '#7a5048', r: 0.0014 }, new: '#8fae5c' },
  'rosa acicularis': { gap: 0.022, parts: { pairs: [[0.32, 1.2, 0.84], [0.64, 1.1, 1]], len: 0.42, end: 0.92 }, leaf: { wide: 0.58, peak: 0.5, tip: 0.65, teeth: 11, quilt: 0.3 },
    twig: { prickles: { every: 0.003, len: [0.002, 0.006], wide: 0.0004, col: '#a07850' } } },
  'rosa arkansana': { gap: 0.017, parts: { pairs: [[0.22, 1.25, 0.72], [0.4, 1.2, 0.86], [0.58, 1.15, 0.96], [0.77, 1.05, 1]], len: 0.3, end: 0.95 }, leaf: { wide: 0.56, peak: 0.6 } },
  // Silver-grey-green, its margins waved, on twigs of brown scurf. (The sun here is warm, and turns a grey leaf to straw: the
  // tint gives back the green and the blue nine photographs have.)
  'elaeagnus commutata': { gap: 0.0095, side: 0.042, stalk: 0.1, weight: 0.25, light: 0.55, flat: 0.2, flip: 0.22, gloss: 0.5, tint: [0.84, 1.02, 1.06], back: [1.15, 1.12, 1.2], through: 0.2,
    leaf: { wide: 0.4, peak: 0.5, foot: 0.08, tip: 0.72, wave: 0.1, droop: 0.15, fold: 0.4, veins: 6, pale: 0.12, quilt: 0.1 },
    twig: { col: '#866b5c', old: '#857a73', r: 0.0015 }, bud: { len: 0.004, wid: 0.0022, col: '#a89a80', lean: 0.4 } },
  // Three felted, quilted leaflets (or five), white beneath.
  'rubus idaeus': { tint: [1.1, 1, 1.3], gap: 0.036, side: 0.11, stalk: 0.32, weight: 0.8, flip: 0.18, gloss: 0.06, back: [3, 2.7, 4], stalkCol: '#a89a62', ribCol: '#9a9058',
    parts: { pairs: [[0.5, 1.25, 0.9]], len: 0.56, end: 0.62, last: 1.12 }, leaf: { wide: 0.62, peak: 0.34, foot: 0.16, tip: 0.9, point: 0.12, teeth: 14, bite: 0.05, twice: true, veins: 8, pale: 0.12, quilt: 0.8, droop: 0.5 },
    twig: { col: '#9c8465', old: '#8b725b', r: 0.0022 }, bud: { len: 0.006, wid: 0.003, col: '#9a6a44', lean: 0.5 } },
  // Hung in twos and threes from spurs on fine purple-brown twigs.
  'betula papyrifera': { side: 0.055, leaf: { wide: 0.68, peak: 0.32, foot: 0.16, tip: 0.95, point: 0.07, teeth: 14, bite: 0.04, droop: 0.4 }, twig: { col: '#5f433d', old: '#4f3f3c', r: 0.0011 } },
  'betula occidentalis': { leaf: { wide: 0.78, peak: 0.36, foot: 0.14, tip: 0.8, teeth: 11, bite: 0.045 }, twig: { col: '#6b453b', old: '#57433d', r: 0.0009 } },
  // Its small kin of the wet meadows (V5.16): thick round leaves on short stalks, a wedge at the foot and a dozen deep round
  // scallops, close along straight warty shoots; red-brown cones and buds on grey twigs in winter (411973876, 354824045, 345425200).
  'betula glandulosa': { gap: 0.0135, side: 0.042, angle: 0.55, aspect: 0.55, stalk: 0.22, weight: 0.2, light: 0.7, stray: 0.9, spur: 3, spurGap: 0.024, flat: 0.3, gloss: 0.42, through: 0.24, back: [1.3, 1.25, 1.45],
    leaf: { wide: 0.98, peak: 0.52, foot: 0.12, base: 0.9, tip: 0.36, teeth: 8, bite: 0.075, twice: false, from: 0.3, veins: 4, pale: 0.4, quilt: 0.2, sunk: 0.1, droop: 0.05, fold: 0.12, cup: 0.12 },
    twig: { col: '#6f4a3c', old: '#77706a', r: 0.0012 }, bud: { len: 0.004, wid: 0.0024, col: '#6a3a2a', lean: 0.25 } },
  // Nearly round, on flat stalks as long as they are.
  'populus tremuloides': { stalk: 0.92, spur: 5, spurGap: 0.034, light: 0.6, stray: 1.4, flip: 0.24, stalkCol: '#a3ab6c', gloss: 0.5, back: [1.5, 1.4, 1.75],
    leaf: { wide: 0.98, peak: 0.44, foot: 0.22, tip: 0.5, base: 0.55, point: 0.08, teeth: 13, bite: 0.022, vein: 'palm', veins: 5, pale: 0.38, droop: 0.12, fold: 0.12 },
    twig: { col: '#826a5b', old: '#88847a', r: 0.0014 }, bud: { len: 0.008, wid: 0.0032, col: '#6a3a2c', lean: 0.2 } },
  // Dark and shining above; beneath silvery with a stain of tan, and seen from under a tree.
  'populus balsamifera': { gap: 0.028, side: 0.105, stalk: 0.36, spur: 4, spurGap: 0.045, weight: 0.95, gloss: 0.65, back: [3.4, 2.5, 5], stalkCol: '#a8a468',
    leaf: { wide: 0.54, peak: 0.28, foot: 0.24, tip: 1, base: 0.6, point: 0.1, teeth: 18, bite: 0.01, veins: 8, pale: 0.4, droop: 0.3 },
    twig: { col: '#91857a', old: '#8f8b82', r: 0.0026 }, bud: { len: 0.019, wid: 0.005, col: '#6b3a28', lean: 0.2 } },
  // Folded along the midrib and hung from red stalks, dark and shining.
  'prunus virginiana': { stalk: 0.17, stalkCol: '#8f5a42', gloss: 0.6, back: [1.6, 1.55, 1.9], leaf: { wide: 0.53, peak: 0.57, foot: 0.12, tip: 0.55, point: 0.08, teeth: 24, bite: 0.012, veins: 10, pale: 0.3, fold: 0.42, droop: 0.6 },
    twig: { col: '#6e554d', old: '#736d67', r: 0.0015 } },
  'prunus pensylvanica': { stalk: 0.17, weight: 1, gloss: 0.5, stalkCol: '#9a5240', spur: 4, spurGap: 0.06, new: '#a38a43', early: 0.45, leaf: { wide: 0.37, peak: 0.34, foot: 0.12, tip: 1.05, point: 0.12, teeth: 26, bite: 0.01, veins: 11, fold: 0.42, droop: 0.8 },
    twig: { col: '#7f4a43', old: '#6c5751', r: 0.0011 } },
  // Blue-white beneath a yellow midrib; its margin waved and only here and there toothed.
  'salix discolor': { gap: 0.0125, stalk: 0.13, gloss: 0.5, back: [2.3, 2.15, 3.6], new: '#94805a', leaf: { wide: 0.34, peak: 0.52, foot: 0.06, tip: 0.85, wave: 0.06, teeth: 7, bite: 0.012, veins: 9, pale: 0.5, droop: 0.5 },
    twig: { col: '#8a7359', old: '#725d4f', r: 0.0017 } },
  'salix bebbiana': { gap: 0.0105, stalk: 0.12, gloss: 0.1, back: [1.9, 1.8, 2.4], leaf: { wide: 0.42, peak: 0.55, tip: 0.7, wave: 0.05, veins: 8, quilt: 0.16, sunk: 0.22, pale: 0.35, droop: 0.4 }, twig: { col: '#7e6156', old: '#756a62', r: 0.0011 } },
  'salix petiolaris': { gap: 0.0095, stalk: 0.1, back: [1.9, 1.85, 2.6], gloss: 0.4, leaf: { wide: 0.17, peak: 0.42, tip: 1, point: 0.06, teeth: 16, bite: 0.006, veins: 10 }, twig: { col: '#84644f', old: '#6f5f54', r: 0.0011 } },
  // Ribbons, grey-green, all along the season's straight shoots.
  'salix interior': { gap: 0.0085, side: 0.115, aspect: 0.44, angle: 0.34, back: [1.35, 1.35, 1.6], gloss: 0.2, leaf: { wide: 0.085, peak: 0.5, tip: 0.9, vein: 'par', veins: 2, teeth: 0, droop: 0.4, fold: 0.18 }, twig: { col: '#8c5234', old: '#a8956c', r: 0.0011 } },
  'salix exigua': { gap: 0.0085, side: 0.105, aspect: 0.44, angle: 0.34, back: [1.15, 1.15, 1.25], gloss: 0.16, leaf: { wide: 0.075, peak: 0.5, tip: 0.95, vein: 'par', veins: 2, teeth: 0, droop: 0.35, fold: 0.2 }, twig: { col: '#80655c', old: '#a29479', r: 0.0011 }, bud: { len: 0.0045, wid: 0.0018, col: '#b5aea6', lean: 0.12 } },        // greyer than the last, with silk on it (377462831, 357216792)
  'crataegus chrysocarpa': { leaf: { wide: 0.88, peak: 0.52, foot: 0.06, tip: 0.55, base: 1, veins: 5 } },
  // V5.19. Widest above the middle, plain to a third of the way up and saw-toothed over it, dark and leathery, and here and there a
  // straight thorn (368778585, 45568354, 169516516, 341376737); and small, grey with down, held up close to the twig (301972367, 430159382, 547708711).
  // An orchard's (V5.21): an apple's broad, a third longer than wide, dull and finely toothed (130442744, 212675006); a pear's a
  // rounded egg with a short point, all but toothless, shining (438245940); a plum's egg-shaped, wrinkled, round-toothed, out
  // after its flowers (368507712, 245597043); a cherry's an ellipse with a drawn point, closely veined, hanging (230957265, 417602377).
  'malus domestica': { early: 0.36, leaf: { wide: 0.72, peak: 0.47, foot: 0.05, tip: 0.6, base: 0.55, point: 0.05, teeth: 22, bite: 0.014, veins: 7, pale: 0.26, quilt: 0.09, sunk: 0.18, fold: 0.26, droop: 0.4, cup: 0.1 } },
  'pyrus communis': { early: 0.32, leaf: { wide: 0.7, peak: 0.4, foot: 0.05, tip: 0.6, base: 0.5, point: 0.1, teeth: 0, veins: 8, pale: 0.3, quilt: 0.03, sunk: 0.12, fold: 0.3, droop: 0.42, wave: 0.05 } },
  'prunus domestica': { late: true, stalk: 0.2, weight: 0.6, gloss: 0.3, spur: 4, spurGap: 0.05, stalkCol: '#8a9560', back: [1.45, 1.4, 1.6], leaf: { wide: 0.6, peak: 0.52, foot: 0.08, tip: 0.62, point: 0.05, teeth: 20, bite: 0.016, veins: 7, pale: 0.26, quilt: 0.12, sunk: 0.26, fold: 0.3, droop: 0.4 },
                        twig: { col: '#74504a', old: '#6c5f59', r: 0.0013 }, bud: { len: 0.004, wid: 0.0024, col: '#5e4038' } },
  'prunus cerasus': { early: 0.22, stalk: 0.24, weight: 1, gloss: 0.6, spur: 4, spurGap: 0.05, stalkCol: '#9a8a56', back: [1.35, 1.35, 1.5], leaf: { wide: 0.55, peak: 0.52, foot: 0.1, tip: 0.66, point: 0.11, teeth: 26, bite: 0.013, twice: true, veins: 10, pale: 0.26, quilt: 0.1, sunk: 0.26, fold: 0.34, droop: 0.55 },
                      twig: { col: '#7a4e40', old: '#6f5c52', r: 0.0014 }, bud: { len: 0.005, wid: 0.003, col: '#6e4232' } },
  'crataegus douglasii': { stalk: 0.2, gloss: 0.5, weight: 0.35, back: [1.35, 1.3, 1.4], leaf: { wide: 0.64, peak: 0.6, foot: 0.03, tip: 0.5, base: 0.75, teeth: 9, bite: 0.075, from: 0.36, veins: 5, pale: 0.22, quilt: 0.05, sunk: 0.17, fold: 0.18 },
    twig: { col: '#6d5b51', old: '#857c73', r: 0.0014, spines: { each: 1, few: 0.2, len: 0.024, wide: 0.0010, col: '#5b3a30' } }, bud: { len: 0.0035, wid: 0.0034, col: '#7a3428', lean: 0.8 } },
  'salix brachycarpa': { gap: 0.0082, side: 0.046, angle: 0.5, stalk: 0.05, lean: 0.62, weight: 0.12, light: 0.4, flat: 0.25, flip: 0.24, gloss: 0.08, through: 0.32, back: [1.3, 1.3, 1.42],
    leaf: { wide: 0.38, peak: 0.5, foot: 0.1, base: 0.85, tip: 0.6, veins: 6, pale: 0.24, quilt: 0.05, droop: 0.1, fold: 0.22 }, twig: { col: '#75655a', old: '#857a72', green: '#a79a8a', r: 0.0013 }, bud: { len: 0.0032, wid: 0.0014, col: '#7b5f51', lean: 0.15 } },
  'shepherdia canadensis': { gloss: 0.18, through: 0.25, back: [2.2, 1.75, 1.7], leaf: { wide: 0.52, peak: 0.4, tip: 0.6, cup: -0.1, pale: 0.1 } },
  // Blunt silver straps in tufts, on silver twigs with a dark spur or a thorn here and there; it flowers before they open (9801114, 99666902, 372481888, 499890722).
  'shepherdia argentea': { through: 0.26, light: 0.5, flat: 0.15, flip: 0.25, lean: 0.75, gloss: 0.12, late: true, tint: [0.84, 1, 1.02], back: [1.12, 1.12, 1.18], leaf: { wide: 0.29, peak: 0.61, foot: 0.09, base: 0.85, tip: 0.3 },
    twig: { col: '#b6b2ad', old: '#9b9691', spines: { each: 1, few: 0.1, len: 0.022, wide: 0.0011, col: '#8f867d' } }, bud: { len: 0.0045, wid: 0.0019, col: '#bdb4a4', lean: 0.55 } },
  'symphoricarpos albus': { },
  'symphoricarpos occidentalis': { gap: 0.026, side: 0.06, leaf: { wide: 0.64, peak: 0.42, wave: 0.03, veins: 6 }, twig: { r: 0.001 } },
  // Rolled under at their margins, rust-coloured wool beneath, clustered to the shoots' ends.
  // (235573647, 44570815, 14124095; in the cold 257798890 and 253556757, every leaf hung along its twig.)
  'ledum groenlandicum': { through: 0.12, gap: 0.0055, side: 0.05, angle: 0.75, aspect: 0.8, bare: 0.4, stalk: 0.05, weight: 0.3, lean: 1.3, flat: 0.25, light: 0.9, flip: 0.08, round: 0.85, gloss: 0.3, back: [2.6, 1.2, 1.4], aged: [0.1, '#8f5630'], winter: [1.06, 0.86, 0.8], hang: 4,
    leaf: { wide: 0.27, peak: 0.52, foot: 0.2, tip: 0.5, base: 0.8, cup: 1.1, fold: 0.1, droop: 0.35, veins: 9, pale: 0.05, quilt: 0.12, sunk: 0.2, net: 0.6 },
    twig: { col: '#9c6a46', old: '#8a7b6f', green: '#a47c58', r: 0.0012, zig: 0.02 }, bud: { len: 0.007, wid: 0.004, col: '#a0793e', lean: 0.1 } },
  // Soft-hairy ovals in two ranks along arching shoots, bronze as they open (387266168, 518511112); red-brown twigs, small red buds (471928087).
  'vaccinium myrtilloides': { gap: 0.0095, side: 0.034, angle: 0.8, aspect: 0.8, ranks: 2, stalk: 0.05, flat: 0.75, weight: 0.3, lean: 0.85, flip: 0.12, gloss: 0.14, back: [1.5, 1.4, 1.5], new: '#a3704c',
    leaf: { wide: 0.46, peak: 0.45, foot: 0.12, tip: 0.8, veins: 6, pale: 0.35, quilt: 0.22, sunk: 0.1, droop: 0.3, fold: 0.26 },
    twig: { col: '#7d5a4e', old: '#85796f', green: '#8a8a55', r: 0.0009, zig: 0.024 }, bud: { len: 0.0034, wid: 0.0017, col: '#7d4a3a', lean: 0.35 } },
  // Thin, bright and finely toothed, in two ranks on green ridged twigs that stay green all winter (387971481, 152043238, 626398260).
  'vaccinium myrtillus': { gap: 0.0088, side: 0.026, angle: 0.65, aspect: 0.72, ranks: 2, stalk: 0.04, flat: 0.75, weight: 0.2, gloss: 0.2, through: 0.42, back: [1.25, 1.2, 1.15],
    leaf: { wide: 0.62, peak: 0.42, foot: 0.24, tip: 0.72, teeth: 12, bite: 0.016, veins: 5, pale: 0.35, quilt: 0.15, droop: 0.15, fold: 0.16 },
    twig: { col: '#7f9a48', old: '#76793f', r: 0.00095, zig: 0.03 }, bud: { len: 0.0036, wid: 0.0016, col: '#a8583c', lean: 0.15 } },
  'spiraea alba': { gap: 0.009, leaf: { wide: 0.26, peak: 0.55 } },
  // V5.16. Narrow and untoothed, felted silver on both faces, crowded and standing up along pale shoots (78862958, 282810513).
  'artemisia cana': { gap: 0.0052, side: 0.034, angle: 0.5, aspect: 0.55, ranks: 0, stalk: 0.02, lean: 0.62, weight: 0.05, light: 0.25, stray: 0.9, flat: 0.1, flip: 0.35, gloss: 0.08, through: 0.3, back: [1.06, 1.06, 1.08],
    leaf: { wide: 0.115, peak: 0.6, foot: 0.12, tip: 0.8, vein: 'par', veins: 1, pale: 0.12, teeth: 0, quilt: 0, droop: 0.05, fold: 0.2 },
    twig: { col: '#b4b2a0', old: '#8a7f70', r: 0.0013, zig: 0.02 }, bud: { len: 0.0025, wid: 0.0016, col: '#a3a592', lean: 0.2 } },
  // V5.19. Three-toothed wedges in tufts along pale shoots, blue-grey with felt on both faces (203708804, 193673520, 156525749).
  'artemisia tridentata': { gap: 0.0075, side: 0.034, angle: 0.55, aspect: 0.6, ranks: 0, stalk: 0.03, lean: 0.6, weight: 0.05, light: 0.25, stray: 0.95, flat: 0.1, flip: 0.35, spur: 6, spurGap: 0.011, gloss: 0.08, through: 0.3, back: [1.05, 1.05, 1.07],
    leaf: { shape: _LR_TRIDENTATA, vein: 'par', veins: 3, pale: 0.14, quilt: 0, droop: 0.05, fold: 0.14 },
    twig: { col: '#b9b7a6', old: '#8f8778', r: 0.0014, zig: 0.024 }, bud: { len: 0.0025, wid: 0.0016, col: '#a3a592', lean: 0.2 } },
  // Threads 3 to 5 cm long, bowed out and up along straight white-green shoots (326849487, 391413311, 699676593).
  'ericameria nauseosa': { gap: 0.0062, side: 0.052, angle: 0.42, aspect: 0.52, ranks: 0, stalk: 0.01, lean: 0.62, weight: 0.12, light: 0.15, stray: 1.0, flat: 0.05, flip: 0.3, gloss: 0.08, through: 0.3, back: [1.04, 1.04, 1.05],
    leaf: { wide: 0.07, peak: 0.5, foot: 0.3, tip: 0.7, vein: 'par', veins: 1, pale: 0.1, quilt: 0, droop: 0.55, fold: 0.2 },
    twig: { col: '#b0b0a8', old: '#7a7064', green: '#bcc6b0', r: 0.0013, zig: 0.008 }, bud: { len: 0.002, wid: 0.0014, col: '#a9a88f', lean: 0.2 } },
  // Narrow and green, standing up along thin green stems (417661380, 615521369, 477865560).
  'gutierrezia sarothrae': { gap: 0.0066, side: 0.04, angle: 0.42, aspect: 0.55, ranks: 0, stalk: 0.01, lean: 0.55, weight: 0.08, light: 0.3, stray: 0.95, flat: 0.05, flip: 0.25, gloss: 0.16, through: 0.24, back: [1.12, 1.1, 1.15],
    leaf: { wide: 0.075, peak: 0.52, foot: 0.3, tip: 0.8, vein: 'par', veins: 1, pale: 0.14, quilt: 0, droop: 0.25, fold: 0.2 },
    twig: { col: '#a99268', old: '#8d7a5c', green: '#84925a', r: 0.0009, zig: 0.01 }, bud: { len: 0.0016, wid: 0.001, col: '#a08a5e', lean: 0.2 } },
  // Short and thick, rolled under at the edge, in tufts all up a shoot white with wool (375365895, 227756363, 311927652).
  'krascheninnikovia lanata': { gap: 0.0072, side: 0.1, angle: 0.34, aspect: 0.3, ranks: 0, stalk: 0.02, lean: 0.72, weight: 0.05, light: 0.15, stray: 1.0, flat: 0.05, flip: 0.3, spur: 5, spurGap: 0.0075, gloss: 0.05, through: 0.3, back: [1.22, 1.2, 1.24],
    leaf: { wide: 0.125, peak: 0.45, foot: 0.45, tip: 0.5, vein: 'par', veins: 1, pale: 0.16, quilt: 0, droop: 0.35, fold: 0.05, cup: 0.5 },
    twig: { col: '#cfc6b2', old: '#a99c86', green: '#c9c9b4', r: 0.0014, zig: 0.012 }, bud: { len: 0.002, wid: 0.0016, col: '#c3b9a2', lean: 0.2 } },
  'ribes oxyacanthoides': { stalk: 0.5, gloss: 0.3, leaf: { shape: _LR_GOOSEBERRY, lobe: [0.75, 1.3], veins: 5, sunk: 0.17 }, twig: { col: '#b3a184', old: '#8b7d6e',
    prickles: { every: 0.006, len: [0.0015, 0.005], wide: 0.0004, col: '#8f5c30' }, spines: { each: 3, len: 0.0095, wide: 0.0006, col: '#8f5c30' } } },
  'ribes hudsonianum': { stalk: 0.75, gloss: 0.18, leaf: { shape: _LR_HUDSON, quilt: 0.08, sunk: 0.19, net: 0.65, veins: 8 } },
  'ribes glandulosum': { stalk: 0.9, gloss: 0.3, leaf: { shape: _LR_SKUNK, lobe: [0.85, 1.7] }, twig: { col: '#8a5f48', old: '#775f50' } },
  'ribes americanum': { stalk: 0.75, gloss: 0.25, leaf: { shape: _LR_AMERICANUM }, twig: { col: '#8d7a66', old: '#6f635a' } },
  'ribes aureum': { stalk: 0.65, gloss: 0.3, leaf: { shape: _LR_AUREUM, lobe: [0.65, 1.2], veins: 5, quilt: 0.05, sunk: 0.14 }, twig: { col: '#8d7766', old: '#75686a' } },
  'ribes triste': { stalk: 0.7, gloss: 0.2, stalkCol: '#a35a4c', leaf: { shape: _LR_TRISTE, quilt: 0.08, sunk: 0.16, net: 0.6, lobe: [0.75, 1.5], veins: 8 }, twig: { col: '#84685a', old: '#75675d' } },
  // V5.02. In two rows along a zigzag shoot and hanging from it like washing from a line, straight-veined, doubly toothed, one side
  // of the foot lower than the other (12192109, 12192107, 429534737, 661687534, 38283344; the bare twig 60673620).
  'ulmus americana': { gap: 0.026, side: 0.08, angle: 0.8, aspect: 0.8, stalk: 0.05, lean: 1.1, weight: 0.95, light: 0.85, flip: 0.14, gloss: 0.24, back: [1.4, 1.35, 1.6],
    leaf: { wide: 0.54, peak: 0.48, foot: 0.24, tip: 0.72, point: 0.1, teeth: 17, bite: 0.05, veins: 14, pale: 0.3, quilt: 0.1, sunk: 0.26, droop: 0.4, fold: 0.26, skew: 0.07 },
    twig: { col: '#7d6857', old: '#6f665d', r: 0.0012, zig: 0.03 }, bud: { len: 0.006, wid: 0.0032, col: '#7a3e2b', lean: 0.55 } },
  // Crowded in a wheel to the end of a stout grey shoot, dark and leathery, pale beneath.
  'quercus macrocarpa': { gap: 0.014, side: 0.1, angle: 0.85, aspect: 0.9, bare: 0.6, tuft: 1, stalk: 0.13, lean: 1.2, flat: 0.35, weight: 0.45, light: 1, stray: 0.7, flip: 0.12, gloss: 0.42, back: [2, 1.75, 2.5], through: 0.4,
    stalkCol: '#a9a866', leaf: { shape: _LR_BUR, other: [_LR_BUR_FOUR, 0.6], ruled: 0.85, veins: 6, pale: 0.42, quilt: 0.06, sunk: 0.16, droop: 0.35, fold: 0.16, wave: 0.03 },
    twig: { col: '#8b8074', old: '#7d766c', r: 0.0023, zig: 0.02 }, bud: { len: 0.0045, wid: 0.0036, col: '#83644c', lean: 0.4 } },
  // V5.17. Broad three-cornered leaves, cut nearly straight across the foot, hung each from a flat yellow stalk as long as it is, and
  // never still (281695816, 175475117, 102950100, 194091429); long resinous green-brown buds on stout twigs (38297204).
  'populus deltoides': { gap: 0.032, side: 0.11, stalk: 0.78, spur: 4, spurGap: 0.045, weight: 0.95, light: 0.62, stray: 1.3, flip: 0.18, gloss: 0.5, back: [1.35, 1.3, 1.5], stalkCol: '#b2b369',
    leaf: { shape: _LR_DELTOIDES, veins: 6, pale: 0.55, fine: 0.4, quilt: 0.03, sunk: 0.05, droop: 0.2, fold: 0.16 },
    twig: { col: '#9a9078', old: '#8c867b', green: '#97956a', r: 0.0026 }, bud: { len: 0.017, wid: 0.0052, col: '#8a7a42', lean: 0.2 } },
  // A willow's leaf on a poplar: a dark shining lance with a pale midrib, on a short reddish stalk (153179944, 153175152, 381922879).
  'populus angustifolia': { gap: 0.02, side: 0.085, stalk: 0.2, spur: 5, spurGap: 0.038, weight: 0.75, light: 0.8, stray: 1.0, flip: 0.16, gloss: 0.45, back: [1.55, 1.45, 1.85], stalkCol: '#a8705a',
    leaf: { wide: 0.3, peak: 0.36, foot: 0.12, base: 0.75, tip: 1, point: 0.08, teeth: 20, bite: 0.01, veins: 10, pale: 0.55, fine: 0.22, quilt: 0.03, sunk: 0.04, droop: 0.4, fold: 0.24 },
    twig: { col: '#b3a897', old: '#a59d90', r: 0.0017 }, bud: { len: 0.013, wid: 0.0042, col: '#5f3d33', lean: 0.18 } },
  // Broad lances run out to a long thin tip, hung in two rows, blue-white beneath (518940393, 428684596, 681313973).
  'salix amygdaloides': { gap: 0.0165, side: 0.1, angle: 0.6, aspect: 0.6, stalk: 0.13, lean: 1.05, weight: 0.95, light: 0.75, flip: 0.18, gloss: 0.42, back: [2, 1.95, 2.9], stalkCol: '#a58a56',
    leaf: { wide: 0.25, peak: 0.34, foot: 0.12, base: 0.75, tip: 1.15, point: 0.14, teeth: 24, bite: 0.006, veins: 14, pale: 0.55, fine: 0.16, quilt: 0.02, sunk: 0.04, droop: 0.6, fold: 0.24 },
    twig: { col: '#b08a4e', old: '#8d7a5e', green: '#a9a25a', r: 0.0012 }, bud: { len: 0.0045, wid: 0.0022, col: '#7d4a2c', lean: 0.15 } },
  // Broad and thick and shining as a laurel's, on yellow stalks, a short drawn point, grey-green beneath (V5.46: 709179723, 92384520, 41048651, 161412506).
  'salix pentandra': { gap: 0.019, side: 0.095, angle: 0.68, aspect: 0.72, stalk: 0.12, lean: 0.95, weight: 0.7, light: 0.85, stray: 0.9, flip: 0.14, gloss: 0.8, back: [1.75, 1.6, 2.6], stalkCol: '#b9b45c',
    leaf: { wide: 0.43, peak: 0.45, foot: 0.16, tip: 0.85, point: 0.09, teeth: 30, bite: 0.004, veins: 10, pale: 0.5, fine: 0.1, quilt: 0.004, sunk: 0.02, droop: 0.35, fold: 0.26 },
    twig: { col: '#63473a', old: '#6e5d50', green: '#9a8548', r: 0.0016 }, bud: { len: 0.0055, wid: 0.0028, col: '#7c5c3c', lean: 0.15 } },
  // Three to five long leaflets, coarsely cut above their middles, hung from a slim stalk; twigs green all winter.
  'acer negundo': { gap: 0.055, side: 0.16, angle: 0.75, stalk: 0.34, lean: 1.15, weight: 0.95, light: 0.75, stray: 1.0, flip: 0.16, gloss: 0.28, back: [1.4, 1.35, 1.65], stalkCol: '#97a164', ribCol: '#a3ad66',
    parts: { pairs: [[0.36, 1.15, 0.86], [0.64, 1.05, 1]], len: 0.55, end: 0.78, last: 1.08 },
    leaf: { shape: _LR_NEGUNDO, vein: 'pinnate', veins: 5, pale: 0.35, quilt: 0.04, sunk: 0.1, droop: 0.5, fold: 0.2 },
    twig: { col: '#969683', old: '#8d8a7c', green: '#939a68', r: 0.0021 }, bud: { len: 0.006, wid: 0.0042, col: '#b9ada6', lean: 0.12 } },
  'acer glabrum': { gap: 0.045, side: 0.1, stalk: 0.75, lean: 1.0, weight: 0.6, light: 0.95, gloss: 0.4, back: [1.6, 1.5, 1.95], stalkCol: '#ab8058',
    leaf: { shape: _LR_GLABRUM, vein: 'palm', lobe: [0.72, 1.45], veins: 7, pale: 0.42, quilt: 0.05, sunk: 0.12, droop: 0.35, fold: 0.18 },
    twig: { col: '#84403f', old: '#7f6a64', green: '#8c4a45', r: 0.0014 }, bud: { len: 0.007, wid: 0.0036, col: '#a3303a', lean: 0.1 } },
  // V5.18. Five shallow lobes as broad as a hand, soft and quilted, lying level one over the next on long stalks (690217437,
  // 706338737, 317422173); three fans at one point, dark and shining with pale veins, on a pink stalk (519294741, 310253516);
  // holly's leaflets in twos and threes, dull, red at the joints, a few leaves of any patch scarlet (261224225, 655362005).
  'rubus parviflorus': { gap: 0.05, side: 0.2, angle: 0.75, aspect: 0.9, least: 2.1, stalk: 0.55, lean: 1.2, weight: 1.0, light: 1.5, stray: 0.5, flat: 0.75, flip: 0.05, gloss: 0.08, back: [1.3, 1.25, 1.45], stalkCol: '#a59a5c',
    leaf: { shape: _LR_THIMBLE, other: [_LR_THIMBLE_BROAD, 0.45], ruled: 0.9, vein: 'palm', lobe: [0.87, 1.75], veins: 8, pale: 0.3, quilt: 0.14, sunk: 0.1, net: 0.35, droop: 0.35, fold: 0.12, cup: 0.06, wave: 0.03 },
    twig: { col: '#8a7267', old: '#7d685d', green: '#96904e', r: 0.0021, zig: 0.02 }, bud: { len: 0.009, wid: 0.0044, col: '#7c5e50', lean: 0.5 } },
  'rhus aromatica': { parts: null, gap: 0.017, side: 0.055, angle: 0.8, aspect: 0.75, stalk: 0.42, lean: 1.0, weight: 0.3, light: 0.9, stray: 0.9, flat: 0.5, flip: 0.1, gloss: 0.52, back: [1.45, 1.4, 1.6], stalkCol: '#b4735e',
    leaf: { shape: _LR_SUMAC, ruled: 0.7, vein: 'palm', lobe: 1.42, veins: 5, pale: 0.4, quilt: 0.02, sunk: 0.04, droop: 0.35, fold: 0.22, cup: 0.12 },
    twig: { col: '#96806a', old: '#877c72', green: '#9a8560', r: 0.0013, zig: 0.024 }, bud: { len: 0.0022, wid: 0.0016, col: '#7a4a38', lean: 0.6 } },
  'mahonia repens': { gap: 0.022, side: 1, angle: 0.8, aspect: 1.1, least: 1.25, stalk: 0.14, lean: 1.15, weight: 0.25, light: 0.85, stray: 1.1, flat: 0.5, flip: 0.06, gloss: 0.3, dark: 0.6, back: [1.32, 1.29, 1.42], stalkCol: '#997058', ribCol: '#a55f50', aged: [0.2, '#8d9c40'],
    winter: [1.2, 0.54, 1.12], rust: '#642c3a', hang: 0.35,
    parts: { pairs: [[0.18, 1.3, 0.95], [0.49, 1.2, 1]], len: 0.375, end: 0.72, last: 1.08 },
    leaf: { shape: _LR_HOLLY, ruled: 0.4, vein: 'pinnate', veins: 5, pale: 0.3, quilt: 0.04, sunk: 0.08, net: 0.3, droop: 0.25, fold: 0.2, cup: 0.05, wave: 0.085 },
    twig: { col: '#89675a', old: '#786356', green: '#8f7359', r: 0.0019, zig: 0.02 }, bud: { len: 0.007, wid: 0.004, col: '#8a5a3c', lean: 0.2 } },
  // Eleven to fifteen narrow leaflets to a leaf, folded and arched, sharply toothed, dark and shining, on a reddish rib (316248636,
  // 448302325); broad ovals with their veins sunk in curves, crowded to the shoots' ends (86841226, 400491517, 146781497).
  'sorbus scopulina': { gap: 0.036, side: 0.17, angle: 0.75, aspect: 0.85, least: 1.75, stalk: 0.16, lean: 0.95, weight: 0.5, light: 1.1, stray: 0.6, flat: 0.6, flip: 0.08, gloss: 0.42, back: [1.4, 1.35, 1.55], stalkCol: '#a3805a', ribCol: '#a58a5a',
    parts: { pairs: [[0.1, 1.2, 0.76], [0.25, 1.2, 0.9], [0.4, 1.17, 0.98], [0.55, 1.13, 1], [0.7, 1.08, 0.97], [0.84, 1.0, 0.92]], len: 0.27, end: 0.92, last: 0.98 },
    leaf: { wide: 0.36, peak: 0.45, foot: 0.24, base: 0.8, tip: 0.95, point: 0.05, teeth: 16, bite: 0.024, from: 0.2, veins: 9, pale: 0.25, fine: 0.4, quilt: 0.03, sunk: 0.05, droop: 0.5, fold: 0.34 },
    twig: { col: '#7d564a', old: '#8a857a', green: '#98824f', r: 0.0026, zig: 0.014 }, bud: { len: 0.012, wid: 0.0052, col: '#5e3430', lean: 0.12 } },
  'endotropis alnifolia': { gap: 0.013, side: 0.085, angle: 0.75, aspect: 0.8, bare: 0.45, stalk: 0.16, lean: 1.0, weight: 0.28, light: 1.1, stray: 0.8, flat: 0.55, flip: 0.1, gloss: 0.42, back: [1.4, 1.35, 1.55], stalkCol: '#a3a35c', new: '#83ad48', early: 0.6,
    leaf: { wide: 0.54, peak: 0.5, foot: 0.12, base: 0.75, tip: 0.72, point: 0.045, teeth: 24, bite: 0.009, vein: 'arc', veins: 7, pale: 0.3, quilt: 0.1, sunk: 0.26, droop: 0.4, fold: 0.2 },
    twig: { col: '#6f6055', old: '#77706a', green: '#a0a45a', r: 0.0015, zig: 0.018 }, bud: { len: 0.006, wid: 0.0026, col: '#6a4a38', lean: 0.2 } },
  // One to three handfuls of leaves up a wand, coarsely toothed above the middle (92781087); a low bush's thick little paddles, dull
  // blue-green, netted, with a rosy edge (246742948, 206078331); small leathery ovals in close pairs, standing half up (187620436).
  'spiraea betulifolia': { gap: 0.016, side: 1, aspect: 0.62, stalk: 0.09, lean: 0.95, weight: 0.25, light: 1.2, stray: 0.8, flat: 0.45, flip: 0.08, gloss: 0.14, back: [1.35, 1.3, 1.55], stalkCol: '#9c7a52',
    leaf: { wide: 0.66, peak: 0.52, foot: 0.12, base: 0.85, tip: 0.6, teeth: 10, bite: 0.05, twice: true, from: 0.36, veins: 6, pale: 0.25, quilt: 0.14, sunk: 0.12, droop: 0.25, fold: 0.16 },
    twig: { col: '#7d594b', old: '#776056', green: '#8a5e46', r: 0.0011, zig: 0.01 }, bud: { len: 0.0035, wid: 0.002, col: '#7a4a34', lean: 0.4 } },
  'vaccinium uliginosum': { gap: 0.0072, side: 0.024, angle: 0.75, aspect: 0.72, stalk: 0.05, lean: 0.8, weight: 0.12, light: 1.2, stray: 0.9, flat: 0.35, flip: 0.14, gloss: 0.08, through: 0.3, back: [1.5, 1.45, 1.6], stalkCol: '#a8705a',
    leaf: { wide: 0.6, peak: 0.6, foot: 0.08, base: 0.85, tip: 0.45, veins: 5, pale: 0.3, quilt: 0.04, sunk: 0.05, net: 0.7, droop: 0.1, fold: 0.12, cup: 0.08 },
    twig: { col: '#7d665c', old: '#6f6766', green: '#96654f', r: 0.0009, zig: 0.024 }, bud: { len: 0.0032, wid: 0.0018, col: '#a5573a', lean: 0.25 } },
  'paxistima myrsinites': { gap: 0.0085, side: 0.036, angle: 0.65, aspect: 0.62, stalk: 0.04, lean: 0.85, weight: 0.08, light: 1.1, stray: 0.7, flat: 0.2, flip: 0.05, gloss: 0.5, through: 0.2, dark: 0.76, back: [1.25, 1.2, 1.3], new: '#a9bf52', aged: [0.018, '#b8883e'],
    winter: [1.0, 0.8, 0.66], hang: 0.2,
    leaf: { wide: 0.54, peak: 0.56, foot: 0.12, base: 0.8, tip: 0.55, teeth: 5, bite: 0.022, from: 0.5, veins: 4, pale: 0.3, quilt: 0.03, sunk: 0.05, droop: 0.05, fold: 0.24, cup: 0.1 },
    twig: { col: '#77554a', old: '#6c584d', green: '#9a9a55', r: 0.0009, zig: 0.012 }, bud: { len: 0.0022, wid: 0.0012, col: '#8a6a3c', lean: 0.3 } },
  // The two vines (22j-twining.js, V4.69). 419191264, 222220774 and 181601975: broad ovals 5 to 8 cm long in pairs, all but
  // stalkless, hung from a slim tan-green shoot, glossy, their midrib pale, blue-white beneath.
  'lonicera dioica': { gap: 0.062, side: 0.21, angle: 0.8, aspect: 0.74, stalk: 0.03, lean: 1.15, weight: 0.62, flat: 0.6, light: 0.9, flip: 0.16, gloss: 0.4,
                       back: [1.75, 1.6, 2.6], leaf: { wide: 0.58, peak: 0.52, foot: 0.16, tip: 0.62, base: 0.6, point: 0.015, veins: 6, pale: 0.3, quilt: 0.05, droop: 0.6, fold: 0.2, wave: 0.02 },
                       twig: { col: '#a98f6a', old: '#9b8462', green: '#a3a45e', r: 0.0012 }, bud: { len: 0.004, wid: 0.002, col: '#a98a5c', lean: 0.5 } },
  // 417626925, 229312431 and 298297864: three leaflets 4 to 7 cm long on thin stalks of their own, each heart-shaped at its
  // foot and drawn to a long point, one or two coarse teeth on some; they hang, tips down, from purple-brown stems.
  'clematis occidentalis': { gap: 0.07, side: 0.24, angle: 0.85, aspect: 0.86, stalk: 0.55, lean: 1.1, weight: 1.0, flat: 0.5, light: 0.75, stray: 1.0, flip: 0.12, gloss: 0.22,
                             stalkCol: '#9a7a62', ribCol: '#8f8a5a', back: [1.3, 1.25, 1.45], parts: { pairs: [[0.3, 1.15, 0.92]], len: 0.56, end: 0.5, last: 1.06 },
                             leaf: { wide: 0.56, peak: 0.24, foot: 0.42, base: 0.6, tip: 1.15, point: 0.1, teeth: 0, veins: 5, pale: 0.2, quilt: 0.12, droop: 0.5, fold: 0.28 },
                             twig: { col: '#7a5a4a', old: '#8f7356', green: '#7c4a52', r: 0.0011 }, bud: { len: 0.007, wid: 0.003, col: '#8a6a4c', lean: 0.6 } },
  // Three or five leaflets of 4 to 6 cm, two or three coarse teeth a side, shining, on a purplish rib (385506969, 600989605).
  'clematis ligusticifolia': { gap: 0.085, side: 0.25, angle: 0.85, aspect: 0.86, stalk: 0.4, lean: 1.05, weight: 0.8, flat: 0.55, light: 0.85, stray: 1.0, flip: 0.12, gloss: 0.34,
                               stalkCol: '#96805a', ribCol: '#8d7f58', back: [1.35, 1.3, 1.5], parts: { pairs: [[0.32, 1.12, 1], [0.68, 1.05, 0.88]], len: 0.37, end: 0.76, last: 1.16 },
                               leaf: { shape: _LR_VIRGINS, ruled: 0.4, vein: 'pinnate', veins: 4, pale: 0.3, quilt: 0.06, sunk: 0.1, droop: 0.4, fold: 0.22 },
                               twig: { col: '#a58f6c', old: '#93816a', green: '#8d6a5a', r: 0.0012 }, bud: { len: 0.004, wid: 0.0024, col: '#8c745a', lean: 0.5 } },
  // V5.39, five that are planted in town. Seven leaflets on a stout pale rib, in pairs along a stout grey shoot (140307032, 6944973);
  // a dusky purple oval, its midrib and its stalk pink (9671932, 76450936); a bright green one, longer and pointed (9947911); a
  // heart uneven at its foot, run out to a slender point, in two rows along a zigzag shoot (9945616, 9947139, 7259805); and an
  // aspen's, with a few coarse blunt waves for teeth, bronze as it opens (41198295, 85167686, 41198335).
  'fraxinus pennsylvanica': { gap: 0.062, side: 0.19, angle: 0.72, aspect: 0.95, least: 1.5, stalk: 0.1, lean: 1.0, weight: 0.85, light: 0.95, stray: 0.7, flat: 0.5, flip: 0.1, gloss: 0.4, back: [1.5, 1.45, 1.65], stalkCol: '#a3a767', ribCol: '#a8ac70',
    early: 0.2, parts: { pairs: [[0.36, 1.1, 0.82], [0.58, 1.1, 0.96], [0.8, 1.0, 1]], len: 0.42, end: 0.9, last: 1.1 },
    leaf: { wide: 0.37, peak: 0.42, foot: 0.14, base: 0.85, tip: 0.95, point: 0.08, teeth: 11, bite: 0.014, from: 0.35, veins: 8, pale: 0.32, fine: 0.55, quilt: 0.06, sunk: 0.16, droop: 0.5, fold: 0.24, skew: 0.03 },
    twig: { col: '#8f887b', old: '#85817a', green: '#8b9362', r: 0.0029, zig: 0.008 }, bud: { len: 0.005, wid: 0.0038, col: '#6e4f3a', lean: 0.12 } },
  'malus adstringens': { early: 0.45, new: '#7c2233', gloss: 0.34, back: [1.5, 1.45, 1.45], stalkCol: '#8f4450', ribCol: '#9a5560',
    leaf: { wide: 0.64, peak: 0.46, foot: 0.08, tip: 0.72, base: 0.6, point: 0.06, teeth: 20, bite: 0.018, veins: 7, pale: 0.3, quilt: 0.08, sunk: 0.16, fold: 0.26, droop: 0.4, cup: 0.1 },
    twig: { col: '#6f4640', old: '#6e5c57', r: 0.0014 }, bud: { len: 0.005, wid: 0.0032, col: '#6a3430' } },
  'malus baccata': { early: 0.42, stalk: 0.44, gloss: 0.36, back: [1.4, 1.35, 1.55], stalkCol: '#a3b06a',
    leaf: { wide: 0.52, peak: 0.46, foot: 0.08, tip: 0.85, base: 0.65, point: 0.09, teeth: 22, bite: 0.012, veins: 7, pale: 0.3, quilt: 0.05, sunk: 0.12, fold: 0.26, droop: 0.45, cup: 0.08 },
    twig: { col: '#7b685c', old: '#746b64', r: 0.0013 } },
  'tilia cordata': { gap: 0.036, side: 0.1, angle: 0.8, aspect: 0.85, ranks: 2, flat: 0.75, stalk: 0.5, lean: 1.1, weight: 0.9, light: 0.95, stray: 0.7, flip: 0.12, gloss: 0.34, back: [1.5, 1.5, 1.8], stalkCol: '#a8b26c',
    leaf: { shape: _LR_LINDEN, vein: 'palm', lobe: 0.85, veins: 7, pale: 0.3, fine: 0.45, quilt: 0.03, sunk: 0.1, droop: 0.35, fold: 0.14 },
    twig: { col: '#74604f', old: '#736a60', green: '#8d9160', r: 0.0014, zig: 0.036 }, bud: { len: 0.0065, wid: 0.0042, col: '#8c4a3a', lean: 0.55 } },
  'populus tremula': { stalk: 0.88, spur: 4, spurGap: 0.04, light: 0.6, stray: 1.3, flip: 0.24, stalkCol: '#a9ab7c', gloss: 0.34, back: [1.55, 1.5, 1.8], new: '#93704a', early: 0.3,
    leaf: { wide: 1.02, peak: 0.46, foot: 0.22, tip: 0.42, base: 0.55, point: 0.02, teeth: 7, bite: 0.06, vein: 'palm', veins: 5, pale: 0.36, droop: 0.12, fold: 0.1, wave: 0.03 },
    twig: { col: '#8c7a62', old: '#8f8a7c', r: 0.0015 }, bud: { len: 0.008, wid: 0.0032, col: '#6f4430', lean: 0.15 } },
  // V5.46, the flowering trees of yards. Eggs on a round foot with a short drawn tip and no teeth, in pairs, hanging (584610149 on a
  // grid, 561705065, 526880634); the wild chokecherry's, wine-dark by June on rose-red stalks, the last ones out still green
  // (528098633, 523213486, 296425852); a cherry's, dull, its veins close and sunk, pale beneath (520623517, 520631632); another's,
  // narrower, run out to a long drawn point (692455529, 426510256); three lobes, the middle one long, on pink stalks (754838289,
  // 512107440); and thirteen to seventeen narrow dull leaflets, pale beneath (390618656, 308596102).
  'syringa reticulata': { gap: 0.046, side: 0.115, angle: 0.72, aspect: 0.85, stalk: 0.17, lean: 1.0, weight: 0.85, light: 0.9, stray: 0.8, flip: 0.12, gloss: 0.3, back: [1.4, 1.35, 1.65], stalkCol: '#9aa562', ribCol: '#a9b070',
    leaf: { wide: 0.6, peak: 0.35, foot: 0.16, base: 0.62, tip: 0.85, point: 0.07, veins: 7, pale: 0.3, fine: 0.6, quilt: 0.05, sunk: 0.15, droop: 0.45, fold: 0.3, wave: 0.02 },
    twig: { col: '#7f6758', old: '#7b7068', green: '#8f8a5c', r: 0.0021 }, bud: { len: 0.005, wid: 0.004, col: '#7c5c42', lean: 0.35 } },
  'prunus schubert': { stalk: 0.19, stalkCol: '#a5485a', ribCol: '#a0525f', gloss: 0.42, back: [1.5, 1.35, 1.5], through: 0.5, new: '#8fa24e', early: 0.85,
    leaf: { wide: 0.53, peak: 0.55, foot: 0.12, tip: 0.55, point: 0.08, teeth: 24, bite: 0.012, veins: 10, pale: 0.3, fold: 0.38, droop: 0.55 },
    twig: { col: '#5f4a44', old: '#6b6560', green: '#8f6a4c', r: 0.0015 } },
  'prunus padus': { gap: 0.022, side: 0.075, stalk: 0.15, stalkCol: '#a0664c', weight: 0.85, light: 0.95, gloss: 0.24, back: [1.5, 1.45, 1.8], early: 0.7,
    leaf: { wide: 0.53, peak: 0.54, foot: 0.1, tip: 0.6, point: 0.08, teeth: 28, bite: 0.01, veins: 12, pale: 0.28, fine: 0.5, quilt: 0.06, sunk: 0.18, fold: 0.3, droop: 0.5 },
    twig: { col: '#67493d', old: '#6a5f58', r: 0.0016 }, bud: { len: 0.009, wid: 0.0032, col: '#5c3c2c', lean: 0.35 } },
  'prunus maackii': { gap: 0.026, side: 0.085, stalk: 0.15, stalkCol: '#a98a58', weight: 0.9, light: 0.9, gloss: 0.3, back: [1.45, 1.4, 1.75], early: 0.6,
    leaf: { wide: 0.5, peak: 0.42, foot: 0.15, tip: 1.05, point: 0.16, teeth: 28, bite: 0.012, veins: 12, pale: 0.28, fine: 0.5, quilt: 0.035, sunk: 0.2, fold: 0.3, droop: 0.75 },
    twig: { col: '#6f4a3a', old: '#8a5a42', r: 0.0015 }, bud: { len: 0.006, wid: 0.0028, col: '#5c3626', lean: 0.3 } },
  'acer ginnala': { turns: 3, gap: 0.04, side: 0.095, stalk: 0.5, lean: 1.0, weight: 0.7, light: 0.95, stray: 0.8, gloss: 0.46, back: [1.4, 1.35, 1.6], stalkCol: '#b5646a', early: 0.75,
    leaf: { shape: _LR_GINNALA, ruled: 0.9, vein: 'palm', lobe: 0.95, veins: 9, pale: 0.34, fine: 0.5, quilt: 0.04, sunk: 0.12, droop: 0.45, fold: 0.22 },
    twig: { col: '#8a6c5c', old: '#83786f', green: '#9a7058', r: 0.0013 }, bud: { len: 0.0036, wid: 0.0024, col: '#8a4c3c', lean: 0.2 } },
  'sorbus aucuparia': { gap: 0.04, side: 0.19, angle: 0.72, aspect: 0.9, least: 1.6, stalk: 0.14, lean: 1.0, weight: 0.65, light: 1.0, stray: 0.7, flat: 0.5, flip: 0.12, gloss: 0.2, back: [1.55, 1.5, 1.9], stalkCol: '#9c9460', ribCol: '#a39c66',
    parts: { pairs: [[0.1, 1.15, 0.78], [0.22, 1.15, 0.9], [0.345, 1.12, 0.98], [0.47, 1.1, 1], [0.6, 1.06, 1], [0.73, 1.02, 0.97], [0.85, 0.95, 0.92]], len: 0.25, end: 0.93, last: 0.96 },
    leaf: { wide: 0.34, peak: 0.46, foot: 0.22, base: 0.8, tip: 0.8, point: 0.03, teeth: 12, bite: 0.032, from: 0.28, veins: 9, pale: 0.25, fine: 0.5, quilt: 0.04, sunk: 0.08, droop: 0.35, fold: 0.28 },
    twig: { col: '#7d6a5e', old: '#8a857e', green: '#8f8a5e', r: 0.0026, zig: 0.01 }, bud: { len: 0.012, wid: 0.005, col: '#5f4e4a', lean: 0.12 } },
  // Five leaflets from the top of one long stalk, hanging like a hand, pointed at both ends, their veins sunk (674611385, 509768365, 552787389); pale stout
  // twigs that turn up at the end, with buds as long as a thumbnail (762855643, 373583199, 673955257).
  'aesculus glabra': { turns: 2.4, gap: 0.075, side: 0.21, angle: 0.8, aspect: 0.95, least: 1.35, stalk: 0.72, lean: 1.05, weight: 2.0, light: 0.6, stray: 0.75, flat: 0.5, flip: 0.1, gloss: 0.34, back: [1.45, 1.4, 1.7], stalkCol: '#a9b070', ribCol: '#b3b87c', early: 0.9, new: '#5f9c3b', bare: 0.5,
    parts: { pairs: [[0, 1.5, 0.74], [0, 0.76, 0.96]], len: 1, end: 0.012, last: 1.04, hang: 0.32 },
    leaf: { wide: 0.33, peak: 0.58, foot: 0.03, base: 1.4, tip: 0.92, point: 0.1, teeth: 20, bite: 0.012, from: 0.25, veins: 13, pale: 0.3, fine: 0.55, quilt: 0.06, sunk: 0.22, droop: 0.85, fold: 0.42 },
    twig: { col: '#9a8f84', old: '#a29a90', green: '#93965f', r: 0.0032, zig: 0.01 }, bud: { len: 0.005, wid: 0.0036, end: [0.017, 0.0076], col: '#94694a', lean: 0.3 } },
  'ribes lacustre': { stalk: 0.7, gloss: 0.5, leaf: { shape: _LR_LACUSTRE, ruled: 1, pale: 0.36, quilt: 0.04, sunk: 0.18, net: 0.45, lobe: [0.9, 1.7], veins: 6 }, twig: { col: '#a98a60', old: '#8a7862',
    prickles: { every: 0.0022, len: [0.002, 0.0065], wide: 0.00045, col: '#8c5f34' }, spines: { each: 3, len: 0.0075, wide: 0.0005, col: '#8c5f34' } } },
};

// What a plant's recorded green is multiplied by in its pictures (linear light),
// so that its crown comes out of this light as green as its photographs are and
// no greener (V4.79, tools/hand_models/greens.py, up to twelve photographs a
// plant). Until then a tint was set against the record alone, and the light and
// the tone curve took the blue out of it after: a currant's leaf had two thirds
// of the blue a currant's leaf has, and looked like plastic.
const LEAF_TINTS = {
  'abies balsamea': [1.7, 1.66, 1.8], 'acer glabrum': [1.18, 1, 1.47], 'acer negundo': [1.01, 1, 1.77], 'alnus alnobetula': [1.2, 1, 1.88], 'alnus incana': [1.47, 1, 1.52], 'amelanchier alnifolia': [1.17, 1, 0.97],
  'artemisia cana': [1.62, 1.68, 2.05], 'artemisia tridentata': [1.7, 1.8, 2.15], 'ericameria nauseosa': [1.85, 1.98, 2.35],
  'krascheninnikovia lanata': [1.7, 1.78, 2.0], 'gutierrezia sarothrae': [2.0, 2.15, 2.9],
  'betula occidentalis': [0.98, 1, 1.05], 'betula papyrifera': [1.09, 1, 1.82],
  'clematis occidentalis': [1.1, 1, 1.2], 'cornus sericea': [1.33, 1, 1.49], 'corylus cornuta': [1.21, 1, 1.92],
  'crataegus chrysocarpa': [1.58, 1, 1.93], 'crataegus douglasii': [0.95, 0.93, 1.15], 'dasiphora fruticosa': [0.89, 1, 1.13],
  'juniperus scopulorum': [1.66, 1.46, 1.42], 'larix laricina': [0.89, 1.05, 1.74], 'ledum groenlandicum': [1.06, 1.12, 1.75],
  'endotropis alnifolia': [1.13, 1, 1.7], 'mahonia repens': [1.11, 1, 1.76], 'paxistima myrsinites': [1.03, 1, 1.13], 'rhus aromatica': [1.03, 1, 2.2],
  'rubus parviflorus': [0.88, 1, 2.3], 'sorbus scopulina': [1.1, 1, 1.53], 'vaccinium uliginosum': [1.08, 1, 2.28],
  'spiraea betulifolia': [1.7, 1.35, 1.95],                       // (nobody has photographed it in summer: two thirds of the way to its kin's green, Spiraea alba's)
  'fraxinus pennsylvanica': [1.11, 1, 1.67], 'malus adstringens': [1.5, 1.5, 2.14], 'malus baccata': [1.25, 1, 1.6], 'populus tremula': [0.98, 1, 1.44], 'tilia cordata': [1.17, 1, 1.62],
  'acer ginnala': [1.16, 1, 1.8], 'aesculus glabra': [1.37, 1, 1.93], 'prunus maackii': [1.14, 1, 1.98], 'prunus padus': [1.1, 1, 2.06], 'sorbus aucuparia': [1.09, 1, 1.99], 'syringa reticulata': [1.21, 1, 1.62],
  'lonicera dioica': [1.09, 1, 1.28], 'lonicera involucrata': [1.29, 1, 1.85], 'pinus banksiana': [1.68, 1.45, 2.6],
  'pinus contorta': [1.5, 1.7, 2.95], 'pseudotsuga menziesii': [1.72, 1.74, 2.4],
  'populus angustifolia': [1.04, 1, 1.21], 'populus balsamifera': [1.43, 1, 1.1], 'populus deltoides': [1.02, 1, 1.64], 'populus tremuloides': [1.3, 1, 1.09],
  'prunus pensylvanica': [1.14, 1, 1.07], 'prunus virginiana': [1.62, 1, 1.65], 'quercus macrocarpa': [1.02, 1, 1.02], 'ribes americanum': [1.14, 1, 1.75], 'ribes aureum': [1.16, 1.05, 1.62],
  'ribes glandulosum': [1.32, 1, 2.04], 'ribes hudsonianum': [1.47, 1, 1.86], 'ribes lacustre': [1.58, 1, 1.52],
  'ribes oxyacanthoides': [1.34, 1, 1.73], 'ribes triste': [1.45, 1, 2.14], 'rosa acicularis': [1.24, 1, 1.4],
  'rosa arkansana': [1.02, 1, 0.93], 'rosa woodsii': [1.17, 1, 1.37], 'salix amygdaloides': [1.12, 1, 1.14], 'salix bebbiana': [0.96, 1, 0.97], 'salix pentandra': [1.23, 1, 1.47],
  'salix discolor': [1.4, 1, 1.17], 'salix brachycarpa': [1.75, 1.85, 2.15], 'salix interior': [1.02, 1, 1.45], 'salix petiolaris': [1.01, 1, 0.9],
  'shepherdia canadensis': [0.9, 1, 1.25], 'symphoricarpos albus': [0.89, 1, 1.01],
  'symphoricarpos occidentalis': [0.96, 1, 0.96], 'ulmus americana': [1.05, 1, 1.11], 'vaccinium myrtilloides': [1.44, 1, 1.85],
  'viburnum edule': [1.28, 1, 1.97], 'viburnum opulus': [1.17, 1, 2.07],
};

// The row for a plant's leaves, or null where 22d-woodysprays.js does not make
// them: needles and scales, leaves in a tuft from the ground, a species nobody
// has given a leaf. Kept once made.
const _LEAF_ROWS = new Map();
function sprigRowFor(p) {
  const d = p && p.drawn;
  if (!d || !(d.leaf_m > 0)) return null;
  if (['needle', 'scale', 'awl'].indexOf(d.leaf_shape) >= 0) return needleRowFor(p);          // 22g-conifers.js
  if (!LEAF_BY_SHAPE[d.leaf_shape] || (d.spray && d.spray !== 'leaf')) return null;
  const key = [p.species || p.genus || '', d.leaf_shape, d.arrangement].join('|').toLowerCase();
  if (_LEAF_ROWS.has(key)) return _LEAF_ROWS.get(key);
  const genus = LEAF_BY_GENUS[(p.genus || '').toLowerCase()], own = LEAF_BY_SPECIES[(p.species || '').toLowerCase()];   // (`species` is the whole name)
  let row = _lrOver(LEAF_BASE, LEAF_BY_SHAPE[d.leaf_shape]);
  if (genus) row = _lrOver(row, genus);
  if (own) row = _lrOver(row, own);
  // An outline drawn by hand is only for a leaf the catalogue calls lobed; its genus' row may be for another's.
  if (row.leaf.shape && !own && d.leaf_shape.indexOf('lobed') < 0) row.leaf = Object.assign({}, row.leaf, { shape: null });
  row.tint = LEAF_TINTS[(p.species || '').toLowerCase()] || row.tint;
  row.per = d.arrangement === 'opposite' ? 2 : 1;
  row.key = key;
  _LEAF_ROWS.set(key, row);
  return row;
}

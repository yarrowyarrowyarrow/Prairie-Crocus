// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── How a tree or a shrub branches (V4.67, F369) ────────────────────────────
//
// The owner, on Silverberry: "Should look more branched and like a shrub"; on
// Balsam Poplar: "Tree form is too skinny at maturity" ("I think the trunk and
// limbs"); and of eighteen woody plants reviewed, eleven were ticked for their
// habit. Until V4.67 a shrub was straight stems from one spot, each with
// straight branches off it and nothing that forked: poles under a haze.
//
// **This works from the leaves back to the ground.** A crown's leafy ends are
// set out first, evenly over the outline the catalogue records (`_hbEnds`).
// Each stem is given the ends nearest its own line. Then a stem that carries
// many goes toward the middle of them, forks, and each arm goes on toward the
// middle of its share, and so on until an arm carries one (`_hbAxis`). So the
// outline is met by construction, no part of a crown is bare because chance
// sent no branch there, and there is a fork wherever wood divides. Wood is as
// thick as the ends beyond it ask: the pipe rule, whose power is worked out
// from what the stem is at the ground and what a twig is at its end.
//
// A row says how a species does it, in numbers read off photographs of whole
// plants and bare branches (docs/plans/V4.67-how-they-branch.md says which):
//
//   stems   times the recorded number of stems, where photographs show another
//   foot    how far apart they stand at the ground, a share of the crown's radius
//   uneven  how unequal they are, 0 to 1
//   thick   times the thickness the pipe estimate gives (WOODY_PIPE, TRUNK_PIPE)
//   stout   how much of a trunk's girth its great limbs keep, 0 to 1: at 1 the
//           wood above a fork is as much as below it, and only the twigs are
//           thinner than that (V5.02)
//   rise    how much steeper a stem sets out than it goes on
//   first   how far toward the middle of its ends a stem goes before it forks
//   fork    the same for the forks after it: [by the foot, by the ends]
//   share   what the lesser arm takes of the ends: [by the foot, by the ends];
//           a half is an even fork, less is a leader with side branches
//   angle   how wide an arm leaves, radians
//   part    how much the other turns away from it: 0 runs straight on, 1 an even Y
//   pair    side branches leave in twos, opposite
//   crook   how far a branch wanders sideways between forks, a share of its length
//   curve   of what is thicker than the second number (metres of radius), into how
//           many lengths it is cut from one bend to the next, to be carried round
//           them: a crooked limb drawn straight from fork to fork is a bent pipe to
//           whoever stands under it (V5.02; at Lifelike, which has the triangles)
//   up      how much its ends turn to the sky; `droop`, how far they then hang
//   arch    how far above its last twigs a branch passes before it comes down to
//           them, a share of the way there: an elm's hang from its arms (V5.02)
//   fill    how far in from the outline ends are found, a share of its radius
//   lobe    how deep the outline's hollows are, the same
//   clump   how far what one branch carries draws together, away from its
//           neighbour's: the gaps in a crown, large between limbs and small
//           between twigs
//   jut     how far a branch's share stands out of the outline or short of it
//   wand    the share of ends that have run up past the rest
//   roof    of a thicket whose every stem is a wand of its own from the root:
//           how far down from its top it falls away to its edge, a share of its
//           height, for the young ones round a patch are the short ones
//   brush   its leaves run up beside their shoots all the way, as a wand's do, and are
//           not laid level to the light: a sagebrush's or a winterfat's, whose lowest
//           shoots had lain out round it like a skirt. The number is how steeply the
//           lowest of them stand (its sine): on a shoot that leans out and down they
//           hung in a beard (V5.19)
//   open    how much of the leaf an even crown is given it wears, where a
//           photograph shows the sky through it (V4.76)
//   per     how many twigs of leaves an end carries, where that is not
//           HABIT_PER_END's: fewer, and the same leaves are on more, smaller ends
//   sky     how far its leafy ends face the sky and not out from the plant, of
//           1.3: 0.7 where a row does not say. What a person looks down on lays
//           its leaves flat to the light, and upright ones let the ground through
//           (V5.18; `faceUp` in 03d-woody.js, as a tree's kind of crown gives it)
// and a tree's, whose trunk runs on up through its crown:
//   limbs   how many main limbs one trunk has when grown
//   limb    how steeply the lowest and the topmost leave it, radians up
//   top     how far up the tree the trunk runs before it is lost among its limbs
//   bole    how much of its girth the trunk loses by its lowest limb
//   sway    how far it wanders off the straight, a share of its height
//   off     how near its trunk a leafy end may be, a share of the crown's radius:
//           at the foot of a round crown, where the outline comes in to it, the
//           lowest limb's were a nest of twigs on the bark (V5.02)
//   shape   its crown's outline from its lowest leaf to its top, shares of its widest at even
//           steps, where none of the catalogue's words is it: a linden's egg (V5.39;
//           `_crownPlan` in 03e-crowns.js, as a conifer's `tier.shape`)
//   split   of one with no leader, an elm: where its trunk divides, from here to
//           here up the tree, into arms that are as good as trunks. Its leaves
//           hang lower than its arms leave. A young one still runs up to its
//           `top`, and divides as it grows (V5.02)
//
// Every number is an estimate and a stated one (P9). A species with no row
// takes its growth form's.

const HABIT_FORMS = {
  clump:   { foot: 0.15, uneven: 0.55, thick: 1.1, rise: 0.35, first: 0.34, fork: [0.46, 0.55], share: [0.3, 0.44], angle: 0.55, part: 0.45, crook: 0.1, up: 0.7, droop: 0, fill: 0.5, lobe: 0.12, clump: 0.1, jut: 0.22, wand: 0.1 },
  thicket: { foot: 0.42, uneven: 0.5, thick: 1, rise: 0.4, first: 0.3, fork: [0.44, 0.55], share: [0.3, 0.42], angle: 0.6, part: 0.4, crook: 0.12, up: 0.8, droop: 0, fill: 0.55, lobe: 0.12, clump: 0.1, jut: 0.22, wand: 0.1 },
  arching: { foot: 0.16, uneven: 0.4, thick: 1, rise: 0.8, first: 0.4, fork: [0.4, 0.5], share: [0.24, 0.36], angle: 0.7, part: 0.2, crook: 0.1, up: 0.5, droop: 0.25, fill: 0.5, lobe: 0.12, clump: 0.1, jut: 0.2, wand: 0.12 },
  tree:    { foot: 0.1, uneven: 0.4, thick: 1.15, rise: 0, first: 0.36, fork: [0.42, 0.52], share: [0.28, 0.42], angle: 0.6, part: 0.35, crook: 0.09, up: 0.5, droop: 0, fill: 0.5, lobe: 0.12, clump: 0.12, jut: 0.25, wand: 0.06,
             limbs: 18, limb: [0.45, 1], top: 0.84, bole: 0.2, sway: 0.01 },
};

// By species over its genus.
const HABITS = {
  'elaeagnus commutata': { foot: 0.5, uneven: 0.8, thick: 1.15, share: [0.24, 0.36], angle: 0.7, part: 0.3, crook: 0.14, up: 1, fill: 0.65, clump: 0.14, jut: 0.3 },
  'amelanchier alnifolia': { foot: 0.2, uneven: 0.9, share: [0.26, 0.4], angle: 0.42, part: 0.35, crook: 0.06, up: 1.3, clump: 0.14, jut: 0.3, wand: 0.18 },
  'cornus sericea': { foot: 0.2, uneven: 0.6, rise: 0, share: [0.4, 0.5], angle: 0.5, part: 0.9, crook: 0.05, up: 1, clump: 0.12, jut: 0.25 },
  viburnum: { foot: 0.18, pair: true, share: [0.4, 0.5], angle: 0.7, crook: 0.05, up: 0.8, clump: 0.12, jut: 0.25 },
  symphoricarpos: { foot: 0.25, pair: true, rise: 0.6, share: [0.4, 0.55], angle: 0.85, crook: 0.16, up: 0.6, droop: 0.3, fill: 0.55 },
  'salix discolor': { foot: 0.25, uneven: 0.9, share: [0.25, 0.4], angle: 0.5, crook: 0.12, up: 1.1, clump: 0.16, jut: 0.35, wand: 0.15 },
  'prunus virginiana': { foot: 0.18, uneven: 0.8, share: [0.26, 0.4], angle: 0.55, up: 0.8, clump: 0.14, jut: 0.3 },
  dasiphora: { stems: 1.4, foot: 0.22, uneven: 0.35, rise: 0.5, first: 0.24, share: [0.4, 0.48], angle: 0.5, crook: 0.12, up: 0.7, fill: 0.25, lobe: 0, clump: 0.05, jut: 0.06, wand: 0.08 },
  ribes: { stems: 1.7, foot: 0.34, thick: 0.62, uneven: 0.75, rise: 0.5, share: [0.3, 0.42], angle: 0.6, crook: 0.13, up: 0.9, droop: 0.12, fill: 0.6, clump: 0.12, jut: 0.24, wand: 0.15 },
  // Low and straggling, long stems with their leaves at the ends; and a low angular bush of many crooked twigs.
  'ledum groenlandicum': { stems: 1.3, foot: 0.42, uneven: 0.7, thick: 0.75, rise: 0.4, first: 0.42, share: [0.32, 0.45], angle: 0.6, crook: 0.15, up: 1.1, fill: 0.55, clump: 0.12, jut: 0.2, wand: 0.12 },
  'vaccinium myrtilloides': { stems: 1.4, foot: 0.5, uneven: 0.7, thick: 0.7, rise: 0.45, share: [0.34, 0.46], angle: 0.75, part: 0.5, crook: 0.18, up: 0.7, fill: 0.6, lobe: 0.15, clump: 0.12, jut: 0.2, wand: 0.12 },
  // V5.16. A broom of straight green twigs (602751233, 626398260); a stiff bush of straight rising shoots (149463653, 345425200);
  // and a dome of crooked stems whose shoots all stand up and out (41251168, 160014048).
  'vaccinium myrtillus': { stems: 1.2, foot: 0.6, uneven: 0.45, thick: 0.6, rise: 0.5, share: [0.34, 0.46], angle: 0.5, part: 0.5, crook: 0.1, up: 1.2, fill: 0.75, lobe: 0.14, clump: 0.08, jut: 0.16, wand: 0.1 },
  'betula glandulosa': { stems: 1.3, foot: 0.3, uneven: 0.7, thick: 0.7, rise: 0.4, share: [0.28, 0.42], angle: 0.55, part: 0.4, crook: 0.08, up: 1.1, fill: 0.65, clump: 0.14, jut: 0.22, wand: 0.12 },
  'artemisia cana': { brush: 0.32, stems: 1.2, foot: 0.12, uneven: 0.4, thick: 1, rise: 0.05, first: 0.34, share: [0.34, 0.46], angle: 0.6, part: 0.5, crook: 0.14, up: 0.45, fill: 0.55, lobe: 0.14, clump: 0.12, jut: 0.18, wand: 0.08 },
  'ribes hudsonianum': { up: 0.7, fill: 0.5 },
  'ribes triste': { stems: 1.6, foot: 0.62, rise: 0.15, first: 0.42, up: 0.45, droop: 0.2, fill: 0.75, jut: 0.1, wand: 0 },
  'ribes glandulosum': { stems: 1.6, foot: 0.62, rise: 0.15, first: 0.42, up: 0.45, droop: 0.2, fill: 0.75, jut: 0.1, wand: 0 },
  salix: { foot: 0.3, share: [0.24, 0.38], angle: 0.45, up: 1.2, wand: 0.15 },
  // A patch of upright wands, from the owner's own photographs of one: 20840881, 421805777, 259164575, 350418658.
  'salix interior': { stems: 1.2, foot: 0.82, uneven: 0.5, thick: 0.8, angle: 0.42, per: 5, roof: 0.48 },
  'salix exigua': { stems: 1.2, foot: 0.82, uneven: 0.5, thick: 0.8, angle: 0.42, per: 5, roof: 0.48 },        // (the two were one species until lately; not read on its own)
  'rosa arkansana': { stems: 2.2, foot: 0.8, rise: 0.6, first: 0.5, angle: 0.5, up: 1.6, droop: 0, fill: 0.9, jut: 0, wand: 0 },
  'populus balsamifera': { thick: 1.75, uneven: 0.6, limbs: 15, limb: [0.35, 0.95], top: 0.82, bole: 0.16, angle: 0.7, crook: 0.16, clump: 0.16, jut: 0.3, sway: 0.006 },
  'populus tremuloides': { open: 0.42, per: 4, fill: 0.65, jut: 0.2, thick: 0.78, limb: [0.25, 0.95], top: 0.88, bole: 0.25, crook: 0.1, clump: 0.09, sway: 0.01 },
  'betula papyrifera': { open: 0.42, per: 3.5, fill: 0.7, clump: 0.05, jut: 0.12, thick: 0.85, limbs: 20, limb: [0.7, 1.1], top: 0.85, bole: 0.25, angle: 0.45, crook: 0.07, up: 0.9, sway: 0.012 },
  // V5.02. A trunk that ends at a fifth of the height in steep arms, which arch out and whose twigs hang (262470616, 210352395);
  // and a stout one that keeps on, with great crooked limbs nearly level, stout and crooked to their ends (84622862, 40448957).
  'ulmus americana': { split: [0.15, 0.24], thick: 1.9, stout: 1, per: 5, uneven: 0.6, first: 0.24, fork: [0.34, 0.5], share: [0.36, 0.46], angle: 0.45, part: 0.5, crook: 0.2, curve: [3, 0.03], up: 0.1, droop: 1.1, arch: 0.5, fill: 0.55, clump: 0.1, jut: 0.2,
                       limbs: 5, limb: [1, 1.25], bole: 0.12, sway: 0.006 },
  'quercus macrocarpa': { thick: 2.1, stout: 1, per: 4, uneven: 0.7, first: 0.22, fork: [0.32, 0.46], share: [0.34, 0.46], angle: 0.85, part: 0.55, crook: 0.34, curve: [3, 0.06], up: 0.4, fill: 0.6, clump: 0.12, jut: 0.24, limbs: 18, limb: [0.05, 0.9], top: 0.64, bole: 0.14, sway: 0.012, off: 0.24 },
  // V5.17. One thick leaning trunk lost at two thirds of the height among a few great crooked limbs, its leaves in clumps with sky
  // between (296800435, 651392303, 351564397); its kin on several slim trunks, narrow and round-topped (588919431).
  'populus deltoides': { thick: 2, stout: 0.6, per: 5, uneven: 0.8, limbs: 12, limb: [0.3, 0.95], top: 0.7, bole: 0.2, angle: 0.75, crook: 0.28, curve: [3, 0.05], share: [0.34, 0.46], clump: 0.2, jut: 0.36, fill: 0.6, lobe: 0.2, sway: 0.014, off: 0.2, droop: 0.2 },
  'populus angustifolia': { thick: 0.72, uneven: 0.6, limbs: 16, limb: [0.5, 1.05], top: 0.86, bole: 0.16, angle: 0.5, crook: 0.1, clump: 0.13, jut: 0.26, sway: 0.012 },
  // Short leaning trunks under a round head of fine twigs, the outer ones arched over and hanging (242824297, 30609383, 170702592).
  'salix amygdaloides': { foot: 0.2, uneven: 0.6, thick: 1.2, per: 5, limbs: 14, limb: [0.3, 0.9], top: 0.7, bole: 0.2, angle: 0.65, crook: 0.16, up: 0.2, droop: 0.8, arch: 0.35, fill: 0.6, clump: 0.1, jut: 0.22, wand: 0 },
  // A trunk that divides low and limbs near the ground, broad and crooked, its side branches in twos (47802719, 618201824); and a
  // shrub of many straight stems spreading as they rise (198301783).
  'acer negundo': { pair: true, thick: 1.5, uneven: 0.7, limbs: 14, limb: [0.2, 0.8], top: 0.66, bole: 0.3, angle: 0.75, crook: 0.26, up: 0.5, droop: 0.35, clump: 0.13, jut: 0.28, sway: 0.02 },
  'acer glabrum': { pair: true, foot: 0.22, uneven: 0.7, rise: 0.3, share: [0.36, 0.48], angle: 0.5, crook: 0.08, up: 1, clump: 0.14, jut: 0.25, wand: 0.1 },
  // V5.18. A thicket of slim canes, each from the root, tall in the middle and stepping down to the grass (690217437, 317422173); a
  // low dome of crooked grey stems (532924496, 172993934); a patch of short stems, their leaves laid flat over one another to the
  // sky (295465757, 251053000, 261224225); a few leaning stems under a broad open crown, its leaves in tufts at the ends (82337659,
  // 175472592).
  'rubus parviflorus': { stems: 2, foot: 0.7, uneven: 0.45, thick: 0.42, angle: 0.45, per: 3, roof: 0.8, open: 1.45 },
  'rhus aromatica': { stems: 2, foot: 0.7, uneven: 0.5, thick: 0.8, rise: 0.05, first: 0.18, share: [0.34, 0.46], angle: 0.75, part: 0.5, crook: 0.18, up: 1.2, fill: 0.3, lobe: 0.2, clump: 0.16, jut: 0.22, wand: 0.03, open: 1.4 },
  'mahonia repens': { stems: 1.2, foot: 0.5, uneven: 0.8, thick: 0.2, first: 0.25, angle: 0.65, crook: 0.08, up: 1.1, droop: 0, sky: 1.05, fill: 0.5, lobe: 0.1, clump: 0, jut: 0, wand: 0.12, per: 2, open: 2.1 },
  'sorbus scopulina': { foot: 0.26, uneven: 0.8, thick: 0.95, rise: 0.25, first: 0.36, share: [0.3, 0.42], angle: 0.6, part: 0.4, crook: 0.1, up: 0.9, fill: 0.55, lobe: 0.22, clump: 0.24, jut: 0.4, wand: 0.18, open: 0.5 },
  // Long arching shoots off a bushy middle (41864569, 146781497); a stand of slim wands (92781087); a low bush of many crooked twigs
  // (206763793, 475491550); and a close dome whose every shoot stands up (449334185, 187620436).
  'endotropis alnifolia': { stems: 1.2, foot: 0.25, uneven: 0.6, thick: 0.85, rise: 0.3, share: [0.3, 0.42], angle: 0.75, crook: 0.12, up: 0.5, droop: 0.12, fill: 0.55, clump: 0.14, jut: 0.24, wand: 0.14 },
  'spiraea betulifolia': { stems: 1.6, foot: 0.85, uneven: 0.6, thick: 0.5, angle: 0.4, per: 5, roof: 0.45 },
  // V5.21, an orchard's four. A short stout trunk that ends low among a few great crooked limbs, broader than high, with upright
  // shoots out of its top (230897714, 349984344, 359754790, 451417866); a leader that keeps on, its limbs steep, narrow when young
  // (388609320, 365998566, 454629351); a low vase of steep limbs under a round top (366295637, 434511868, 31317306); and a trunk
  // that divides at a metre into three or four steep limbs, their twigs fine and close (168216186, 282480767).
  'malus domestica': { split: [0.2, 0.34], thick: 1.55, stout: 0.7, per: 5, uneven: 0.7, first: 0.24, fork: [0.36, 0.5], share: [0.34, 0.46], angle: 0.8, part: 0.5, crook: 0.26, curve: [3, 0.03], up: 0.7, droop: 0.12, fill: 0.62, lobe: 0.12, clump: 0.1, jut: 0.24, wand: 0.12,
                       limbs: 6, limb: [0.45, 1.05], bole: 0.1, sway: 0.012, off: 0.2 },
  'pyrus communis': { thick: 1.3, uneven: 0.6, limbs: 14, limb: [0.75, 1.2], top: 0.84, bole: 0.2, angle: 0.42, crook: 0.14, share: [0.32, 0.44], up: 1, fill: 0.6, lobe: 0.12, clump: 0.15, jut: 0.26, wand: 0.12, sway: 0.014 },
  'prunus domestica': { split: [0.16, 0.26], thick: 1.25, stout: 0.5, per: 5, uneven: 0.6, first: 0.26, fork: [0.38, 0.5], share: [0.34, 0.46], angle: 0.6, part: 0.45, crook: 0.18, curve: [2, 0.03], up: 0.8, fill: 0.66, lobe: 0.1, clump: 0.08, jut: 0.2, wand: 0.12,
                        limbs: 6, limb: [0.7, 1.12], bole: 0.1, sway: 0.012, off: 0.2 },
  'prunus cerasus': { split: [0.2, 0.3], thick: 1.2, stout: 0.45, per: 5, uneven: 0.5, first: 0.28, fork: [0.4, 0.52], share: [0.34, 0.46], angle: 0.5, part: 0.45, crook: 0.12, up: 0.7, droop: 0.12, fill: 0.62, lobe: 0.1, clump: 0.1, jut: 0.2, wand: 0.06,
                      limbs: 4, limb: [0.85, 1.15], bole: 0.1, sway: 0.01, off: 0.18 },
  // V5.39, planted in town. A straight trunk that forks at a third into a few heavy limbs climbing steeply (6944973, 134159425);
  // a low one into several under a round head, and the white one's taller and straighter (39851763, 91683144; 131625556, 130177903); a dense
  // egg, pointed, of many limbs off one straight trunk, the low ones level and turned up, its twigs hanging (1133152, 130587532,
  // 7259819); and a column, its every limb climbing beside its trunk (92603451, 41493024, 71523421).
  'fraxinus pennsylvanica': { pair: true, thick: 1.35, stout: 0.5, per: 5, uneven: 0.6, limbs: 11, limb: [0.7, 1.12], top: 0.64, bole: 0.18, first: 0.3, fork: [0.4, 0.52], share: [0.34, 0.46], angle: 0.5, part: 0.45, crook: 0.14, curve: [2, 0.04], up: 0.75, fill: 0.58, lobe: 0.14, clump: 0.14, jut: 0.26, wand: 0.05, sway: 0.008, off: 0.16,
                              shape: [0.6, 0.86, 0.98, 1, 0.98, 0.91, 0.79, 0.58, 0.24] },
  'malus adstringens': { split: [0.14, 0.26], thick: 1.3, stout: 0.55, per: 5, uneven: 0.6, first: 0.24, fork: [0.36, 0.5], share: [0.34, 0.46], angle: 0.62, part: 0.5, crook: 0.2, curve: [2, 0.03], up: 0.85, fill: 0.62, lobe: 0.14, clump: 0.1, jut: 0.24, wand: 0.12,
                         limbs: 6, limb: [0.6, 1.1], bole: 0.1, sway: 0.012, off: 0.2 },
  'malus baccata': { split: [0.16, 0.26], thick: 1.25, stout: 0.55, per: 5, uneven: 0.6, first: 0.26, fork: [0.38, 0.5], share: [0.32, 0.44], angle: 0.48, part: 0.42, crook: 0.13, curve: [2, 0.03], up: 1.05, droop: 0.1, fill: 0.62, lobe: 0.14, clump: 0.1, jut: 0.24, wand: 0.12,
                     limbs: 6, limb: [0.8, 1.2], bole: 0.1, sway: 0.01, off: 0.18 },
  'tilia cordata': { thick: 1.3, stout: 0.3, per: 5, uneven: 0.5, limbs: 30, limb: [0.08, 0.95], top: 0.9, bole: 0.2, angle: 0.55, crook: 0.1, share: [0.32, 0.44], up: 0.2, droop: 0.45, fill: 0.55, lobe: 0.09, clump: 0.1, jut: 0.15, wand: 0.02, sway: 0.005,
                     shape: [0.66, 0.9, 1, 1, 0.94, 0.82, 0.65, 0.42, 0.12] },
  'populus tremula': { thick: 0.95, per: 4, uneven: 0.45, limbs: 34, limb: [1.2, 1.42], top: 0.93, bole: 0.16, angle: 0.24, part: 0.3, crook: 0.06, share: [0.26, 0.4], up: 1.5, fill: 0.7, lobe: 0.06, clump: 0.05, jut: 0.14, wand: 0.08, sway: 0.004, open: 0.6,
                       shape: [0.66, 0.9, 1, 1, 0.97, 0.9, 0.77, 0.55, 0.14] },
  // V5.46, the flowering trees of yards. Seven or eight limbs off the top of a clear trunk, under a round head (518537968, 523549948,
  // 593444388); a leader that runs up out of a broad foot of nearly level limbs (296425907, 534253114, 156339736); a broad egg on a
  // short trunk, leafy nearly to the ground (682297433, 131263071, 659167718); a fan of leaning trunks from the ground (754838142,
  // 202323871, 89607503); an oval of steep limbs (390618054, 575172854, 177592705); eight or ten steep limbs from one place on a
  // short copper trunk (185517565, 360638121, 659176345); and as many great ones from a metre up, under a round dense head
  // as wide as it is tall (313251937, 709179738, 224466624).
  'syringa reticulata': { pair: true, thick: 1.35, stout: 0.8, per: 5, uneven: 0.5, limbs: 7, limb: [0.5, 1.0], top: 0.6, bole: 0.14, first: 0.28, fork: [0.38, 0.5], share: [0.36, 0.48], angle: 0.5, part: 0.48, crook: 0.13, curve: [2, 0.045], up: 0.9, fill: 0.55, lobe: 0.16, clump: 0.14, jut: 0.2, wand: 0.06, sway: 0.01, off: 0.34, shape: [0.56, 0.8, 0.93, 0.99, 1, 0.96, 0.86, 0.66, 0.3], split: [0.25, 0.34] },
  'prunus schubert': { thick: 1.2, stout: 0.4, per: 5, uneven: 0.65, limbs: 15, limb: [0.5, 1.15], top: 0.84, bole: 0.18, first: 0.3, fork: [0.4, 0.52], share: [0.32, 0.44], angle: 0.5, part: 0.42, crook: 0.14, curve: [2, 0.03], up: 0.8, fill: 0.55, lobe: 0.15, clump: 0.12, jut: 0.26, wand: 0.1, sway: 0.012, off: 0.16, shape: [0.52, 0.8, 0.96, 1, 0.96, 0.87, 0.73, 0.53, 0.22] },
  'prunus padus': { thick: 1.25, stout: 0.5, per: 5, uneven: 0.8, limbs: 18, limb: [0.4, 1.15], top: 0.72, bole: 0.16, first: 0.3, fork: [0.4, 0.52], share: [0.34, 0.46], angle: 0.52, part: 0.45, crook: 0.14, curve: [2, 0.03], up: 0.5, droop: 0.35, fill: 0.5, lobe: 0.18, clump: 0.15, jut: 0.34, wand: 0.15, sway: 0.01, off: 0.16, shape: [0.68, 0.87, 0.97, 1, 0.96, 0.86, 0.72, 0.52, 0.22] },
  'acer ginnala': { pair: true, foot: 0.14, uneven: 0.35, rise: 0.1, thick: 1.2, stout: 0.4, per: 5, first: 0.3, fork: [0.4, 0.52], share: [0.36, 0.48], angle: 0.52, part: 0.45, crook: 0.14, curve: [2, 0.025], up: 0.7, droop: 0.1, fill: 0.55, lobe: 0.12, clump: 0.1, jut: 0.12, wand: 0.05, shape: [0.5, 0.78, 0.95, 1, 1, 0.94, 0.82, 0.6, 0.24], off: 0.34 },
  'sorbus aucuparia': { thick: 1.2, stout: 0.45, per: 5, uneven: 0.5, limbs: 16, limb: [0.5, 1.15], top: 0.76, bole: 0.18, first: 0.3, fork: [0.4, 0.52], share: [0.34, 0.46], angle: 0.5, part: 0.45, crook: 0.12, curve: [2, 0.03], up: 0.9, droop: 0.1, fill: 0.55, lobe: 0.14, clump: 0.12, jut: 0.24, wand: 0.08, sway: 0.01, off: 0.16, shape: [0.56, 0.83, 0.97, 1, 0.99, 0.92, 0.79, 0.58, 0.22] },
  'prunus maackii': { thick: 1.3, stout: 0.6, per: 5, uneven: 0.6, limbs: 9, limb: [0.55, 1.15], top: 0.66, bole: 0.16, first: 0.3, fork: [0.4, 0.52], share: [0.34, 0.46], angle: 0.48, part: 0.45, crook: 0.14, curve: [2, 0.035], up: 0.9, droop: 0.1, fill: 0.5, lobe: 0.17, clump: 0.14, jut: 0.28, wand: 0.12, sway: 0.01, off: 0.2, shape: [0.5, 0.78, 0.94, 1, 1, 0.94, 0.81, 0.6, 0.26], split: [0.2, 0.28] },
  'salix pentandra': { uneven: 0.6, thick: 1.5, stout: 0.9, per: 6, limbs: 9, limb: [0.5, 1.15], top: 0.6, bole: 0.12, first: 0.28, fork: [0.4, 0.52], share: [0.36, 0.48], angle: 0.5, part: 0.46, crook: 0.14, curve: [2, 0.05], up: 0.8, droop: 0.15, fill: 0.6, lobe: 0.16, clump: 0.09, jut: 0.18, wand: 0.1, sway: 0.01, off: 0.5, shape: [0.72, 0.92, 1, 1, 0.99, 0.95, 0.86, 0.68, 0.34], split: [0.1, 0.16] },
  // An egg, broadest a third of the way up, in clumps with the sky between them, on a clear pale trunk; twigs that turn up at their ends
  // (704949492, 30572793, 422760000, 574409920, 567912725; bare, 111794058, 252917993).
  'aesculus glabra': { pair: true, thick: 1.25, stout: 0.5, per: 5, uneven: 0.6, limbs: 12, limb: [0.5, 1.15], top: 0.74, bole: 0.16, first: 0.3, fork: [0.4, 0.52], share: [0.34, 0.46], angle: 0.5, part: 0.48, crook: 0.15, curve: [2, 0.04], up: 0.9, fill: 0.5, lobe: 0.22, clump: 0.18, jut: 0.34, wand: 0.03, sway: 0.01, off: 0.2, shape: [0.5, 0.82, 0.98, 1, 0.96, 0.87, 0.74, 0.55, 0.25] },
  'vaccinium uliginosum': { stems: 1.4, foot: 0.58, uneven: 0.7, thick: 0.65, rise: 0.2, first: 0.15, share: [0.34, 0.46], angle: 0.7, part: 0.5, crook: 0.2, up: 0.9, fill: 0.5, lobe: 0.24, clump: 0.17, jut: 0.2, wand: 0.1, open: 0.75 },
  'paxistima myrsinites': { stems: 1.15, pair: true, foot: 0.7, uneven: 0.45, thick: 0.6, rise: 0.05, first: 0.1, share: [0.4, 0.5], angle: 0.65, crook: 0.1, up: 0.85, droop: 0.2, fill: 0.4, lobe: 0.14, clump: 0.14, jut: 0.14, wand: 0.05 },
  rosa: { foot: 0.5, rise: 0.8, share: [0.22, 0.34], angle: 0.8, up: 0.7, droop: 0.25, fill: 0.6, clump: 0.12, jut: 0.3, wand: 0.2 },
  // V5.19. A few short twisted trunks from one foot, bare below, crooked to their ends (110262286, 243209617, 261097519); a broom
  // of straight stems (251213566, 325399794); a dome of thin ones from one crown (418361662, 11161005); and upright wands (243979548).
  'artemisia tridentata': { brush: 0.7, foot: 0.13, uneven: 0.9, thick: 1.5, rise: 0, first: 0.3, share: [0.36, 0.48], angle: 0.75, part: 0.55, crook: 0.32, up: 1.5, fill: 0.55, lobe: 0.3, clump: 0.22, jut: 0.35, wand: 0.06 },
  'ericameria nauseosa': { brush: 0.6, stems: 1.2, foot: 0.2, uneven: 0.35, thick: 0.75, rise: 0.3, first: 0.36, share: [0.26, 0.38], angle: 0.34, part: 0.4, crook: 0.06, up: 2.4, fill: 0.7, lobe: 0.14, clump: 0.18, jut: 0.12, wand: 0.14 },
  'gutierrezia sarothrae': { brush: 0.2, foot: 0.08, uneven: 0.12, thick: 0.6, rise: 0.2, first: 0.3, share: [0.24, 0.36], angle: 0.5, crook: 0.07, up: 0.12, fill: 0.45, lobe: 0.05, clump: 0.06, jut: 0.05, wand: 0.05 },
  'krascheninnikovia lanata': { brush: 0.8, stems: 1.2, foot: 0.62, uneven: 0.6, thick: 0.6, rise: 0.4, first: 0.24, share: [0.2, 0.32], angle: 0.3, crook: 0.1, up: 3, fill: 0.7, lobe: 0.1, clump: 0.08, jut: 0.1, wand: 0.2 },
  // Long stems that arch out and down, dark, their leaves in tufts (583843655, 276420907, 195168218); several trunks from one
  // foot under a round head of crooked thorny twigs (373614819, 276419218); a low bush, its silver shoots all standing (538637816).
  'ribes aureum': { stems: 1.2, foot: 0.28, uneven: 0.6, thick: 0.75, rise: 0.9, up: 0.7, droop: 0.55, arch: 0.2, fill: 0.6, crook: 0.1, wand: 0.2 },
  'crataegus douglasii': { foot: 0.12, uneven: 0.5, thick: 1.25, rise: 0.2, first: 0.26, share: [0.3, 0.42], angle: 0.75, part: 0.45, crook: 0.2, up: 0.5, fill: 0.6, lobe: 0.06, clump: 0.04, jut: 0.12, wand: 0.08 },
  'salix brachycarpa': { stems: 1.2, foot: 0.34, uneven: 0.6, thick: 0.85, crook: 0.14, up: 1.4, fill: 0.6, lobe: 0.14, clump: 0.12, jut: 0.16, wand: 0.08 },
  // A stand of slim wands, each from the root and ending in its flowers (52047556, 7973373, 247869098); an irregular bush of many
  // stems from low down, a few shoots run up past the rest (115121265, 233820146), its side twigs in twos at right angles (499890722).
  'spiraea alba': { stems: 2, foot: 0.88, uneven: 0.55, thick: 0.55, angle: 0.3, per: 3, roof: 0.45 },
  'shepherdia argentea': { pair: true, stems: 1.6, foot: 0.42, uneven: 0.9, thick: 1.1, rise: 0.2, first: 0.1, share: [0.34, 0.46], angle: 0.95, part: 0.5, crook: 0.2, up: 0.6, droop: 0.12, fill: 0.75, lobe: 0.3, clump: 0.2, jut: 0.42, wand: 0.16 },
};

const HABIT_PER_END = { shrub: 5, tree: 7 };          // leafy branch ends to each twig that is drawn
const HABIT_ELBOW = 0.8;                               // the most one length of a limb turns from the last (`curve`)
const HABIT_ROOF = 1.6;                                 // how a patch of wands falls away (`roof`): as the distance from its middle to this power
const HABIT_ASIDE = 0.29;                              // how far to the side of its shoot a `brush`'s leaves reach, a share of their length (`off`, 03d-woody.js)
const HABIT_LOW = { share: 0.08, upto: 0.25 };         // low shoots among a shrub's stems: of its ends, and how far up from its lowest leaf

const _hbLen = (a) => _lbLen(a[0], a[1], a[2]);
const _hbDot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// The row a plant branches by: its species' over its genus's over its form's.
// None for a mat, which lies on the ground and has nothing to fork up from
// (only the junipers are, and they have bodies of their own), or for a plant
// told to be drawn by the general rules (a picture tool's switch): their
// skeleton is the older one.
function woodyHabitFor(p) {
  const d = p && p.drawn;
  if (!d || p.by_rule || HABIT_FORMS.off || d.form === 'mat') return null;
  const sp = (p.species || '').toLowerCase(), key = sp.indexOf(' ') > 0 ? sp : ((p.genus || '') + ' ' + sp).toLowerCase();
  const base = HABIT_FORMS[d.body === 'crown' ? 'tree' : d.form] || HABIT_FORMS.clump;
  return Object.assign({}, base, HABITS[key.split(' ')[0]] || {}, HABITS[key] || {});
}

// For a body's name in the store: one drawn each way is two bodies.
function woodyHabitKey(p) { return woodyHabitFor(p) ? '|habit' : ''; }

// ── the leafy ends ──────────────────────────────────────────────────────────

// `n` ends over the crown, from the bottom of its outline to the top a golden
// angle apart, which is even whatever the outline (and thinner toward its foot,
// which the rest shades); each a little out of its place, some of them inside.
// `h`: how long a leafy branch end is, whose leaves stand past its twig's end
// and so make the outline. They stand to its sides as well (`G.wide`), which is
// lost in a big crown and a good part of a small one: a Prairie Rose is half a
// metre high and its leafy ends are a third of one across.
function _hbEnds(G, hb, n, h) {
  if (hb.roof) return _hbPatch(G, hb, n, h);
  const { H, R } = G.P, rng = G.rng, K = 48, acc = [0], out = [];
  const wide = (t) => R * (G.env(_wdClamp(t, 0, 1)) || 0);       // (just under its lowest leaf an outline is no number)
  const foot = G.P.base || G.P.clear || 0, lit = (t) => _wdClamp(0.4 + 2 * (t - foot), 0.4, 1);
  for (let i = 0; i < K; i++) {
    const a = wide((i + 0.02) / K), b = wide((i + 0.98) / K);
    acc.push(acc[i] + (a + b) / 2 * _lbLen2(b - a, H / K) * lit(i / K));
  }
  // Hollows in the outline: three slow waves across the crown.
  const waves = [0, 1, 2].map(() => ({ v: _lbUnit([rng() - 0.5, (rng() - 0.5) * 0.8, rng() - 0.5]), f: 2.4 + 2.6 * rng(), at: rng() * 6.283 }));
  // Few of them fall where a crown is narrow at its foot, and those face the
  // ground and stand clear of it: a shrub was bare for twice as high as it is
  // recorded. There, among the stems, some are shoots that stand up (V4.76).
  const low = G.P.trunks || h > 0.125 * H || wide(foot + 0.04) > 0.7 * R ? 0 : Math.round(HABIT_LOW.share * n), high = n - low;
  const turn = rng() * 6.283, gap = Math.sqrt(6.283 * acc[K] / high);
  for (let i = 0, k = 0; i < high; i++) {
    const want = acc[K] * (i + 0.2 + 0.6 * rng()) / high;
    while (k < K - 1 && acc[k + 1] < want) k++;
    const t = (k + (want - acc[k]) / Math.max(1e-9, acc[k + 1] - acc[k])) / K, r = wide(t);
    const a = turn + i * 2.39996 + (rng() - 0.5) * 0.8 * gap / Math.max(r, gap), cs = Math.cos(a), sn = Math.sin(a);
    const slope = (wide(t + 0.03) - wide(t - 0.03)) / (0.06 * H), l = _lbLen2(1, slope), nr = 1 / l, ny = -slope / l;
    let w = 0;
    for (const o of waves) w += Math.cos(o.f * (o.v[0] * cs * r + o.v[1] * (t - 0.5) * H + o.v[2] * sn * r) / R + o.at) / 3;
    const deep = (hb.fill * Math.pow(rng(), 1.7) + hb.lobe * (0.5 - 0.5 * w)) * Math.min(r, 0.5 * H);
    const y = ny + hb.up * (0.7 + 0.6 * rng()) - hb.droop * r / R;
    let d = _lbUnit([cs * nr + (rng() - 0.5) * 0.35, y, sn * nr + (rng() - 0.5) * 0.35]);
    if (d[1] < hb.brush) d = _lbMix([cs, 0, sn], [0, 1, 0], Math.sqrt(1 - hb.brush * hb.brush), hb.brush);      // (under a crown's edge they had pointed at the ground)
    const beside = Math.max(0, G.wide * (1 - Math.abs(cs * d[0] + sn * d[2])) - 0.12 * R);
    const s = Math.max(0, r - nr * deep - beside), run = rng() < hb.wand ? 0.9 * rng() * Math.min(h, 0.09 * H) : 0, far = run - 0.6 * h;    // (its leaves reach past its twig)
    out.push(_hbWithin(G, { b: [cs * s + d[0] * far, t * H - ny * deep + d[1] * far, sn * s + d[2] * far], d, run }));
  }
  for (let i = 0; i < low; i++) {
    const t = foot + HABIT_LOW.upto * Math.pow((i + rng()) / low, 0.8), s = wide(t) * Math.sqrt(rng()), a = turn + i * 2.39996, cs = Math.cos(a), sn = Math.sin(a);
    const d = _lbUnit([0.5 * cs + (rng() - 0.5) * 0.4, 1, 0.5 * sn + (rng() - 0.5) * 0.4]);
    out.push(_hbWithin(G, { b: [cs * s - 0.5 * h * d[0], t * H - 0.5 * h * d[1], sn * s - 0.5 * h * d[2]], d, run: 0 }));
  }
  // Up to the recorded height, all of them together, by where the leaves at the
  // highest one's tip really stand (their picture starts short of its end:
  // 03d-woody.js). A body is stretched to fit what falls short, and a knee-high
  // rose's leaves had come out a fifth too long (V4.76).
  const past = (G.P.sprig ? 1 - WOODY_SHORT : 1) * h, tip = (q) => q.b[1] + past * q.d[1], top = out.reduce((x, q) => (tip(q) > tip(x) ? q : x), out[0]);
  const lift = top && top.b[1] > 0 ? _wdClamp((0.97 * H - past * top.d[1]) / top.b[1], 1, 1.6) : 1;
  for (const q of out) q.b[1] *= lift;
  return out;
}

// The ends of a patch of wands: where its stems put them, and not dealt over an
// outline for the stems to reach, which had a Sandbar Willow's shoots cross from
// one stem to the next (the owner: *"The whole structure is wrong. As a shrub
// this is essential."*). The stems stand over the whole patch, straight and
// nearly upright, tall in its middle and short at its edge, and one in four of
// them is young, up to a man's knee or his waist: they are what makes a thicket
// leafy to the ground. Up each, all round it, its side shoots leave at a narrow
// angle and run up beside it, the lower the longer. `on`, its stem; `t`, how far
// up that it leaves (1, the stem's own end).
function _hbPatch(G, hb, n, h) {
  const { H, R } = G.P, rng = G.rng, N = _wdClamp(Math.round(G.P.stems * (hb.stems || 1)), 1, WOODY_STEMS_MAX), rot = rng() * 6.283;
  const past = (G.P.sprig ? 1 - WOODY_SHORT : 1) * h, out = [], stems = [];
  let sum = 0;
  G.floor = Math.min(G.floor, G.bare + 0.03 * H);                   // (its shoots stand, and hang no leaves under where they start)
  for (let i = 0; i < N; i++) {
    const fr = Math.sqrt((i + 0.4) / N), a = rot + i * 2.39996 + (rng() - 0.5) * 0.5, u = [Math.cos(a), 0, Math.sin(a)], w = rng() * 6.283;
    const tall = H * (1 - hb.roof * Math.pow(fr, HABIT_ROOF)) * (i % 4 === 3 ? 0.3 + 0.35 * rng() : i ? 1 - 0.5 * hb.uneven * rng() * rng() : 1);
    // It leans outward a little, more the further out, and a little any way.
    const at = _lbAdd([0, 0, 0], u, R * hb.foot * fr), lean = _lbMix(u, [Math.cos(w), 0, Math.sin(w)], (0.03 + 0.07 * fr) * tall, 0.05 * tall * rng());
    const y = Math.max(0.6 * tall, 0.97 * tall - past), top = [at[0] + lean[0], y, at[2] + lean[2]];
    stems.push({ at, top, tall, go: _lbUnit([1.6 * lean[0], y, 1.6 * lean[2]]) });
    sum += Math.pow(tall, 1.25);
  }
  stems.forEach((s, i) => {
    out.push(_hbWithin(G, { b: s.top, d: s.go, run: 0, on: s, t: 1 }));
    const M = Math.max(1, Math.round(n * Math.pow(s.tall, 1.25) / sum) - 1), low = 0.02 * H / s.tall, turn = rng() * 6.283;
    for (let j = 0; j < M; j++) {
      const t = low + (0.93 - low) * Math.pow((j + 0.2 + 0.6 * rng()) / M, 1.15), a = turn + j * 2.39996, e = hb.angle * (0.8 + 0.5 * rng());
      const long = Math.min(0.5 * s.tall, h * (0.85 + (0.4 + 0.9 * rng()) * (1 - t))), v = [Math.cos(a), 0, Math.sin(a)];
      const p = _hbOn(s, t), d = _lbUnit(_lbMix(s.go, v, Math.cos(0.6 * e), Math.sin(0.6 * e)));
      out.push(_hbWithin(G, { b: _lbAdd(p, _lbUnit(_lbMix(s.go, v, Math.cos(e), Math.sin(e))), long), d, run: 0, on: s, t }));
    }
  });
  return out;
}

// A wand's own line, `t` of the way up it: it sets out upright and leans as it goes.
function _hbOn(s, t) {
  const k = t * (0.4 + 0.6 * t);
  return [s.at[0] + (s.top[0] - s.at[0]) * k, s.top[1] * t, s.at[2] + (s.top[2] - s.at[2]) * k];
}

// Its wood: each stem one line from its foot in the ground to its end, thinner
// past every shoot it gives off, and each shoot from there to its own.
function _hbWands(G, hb, ends) {
  for (const s of new Set(ends.map((q) => q.on))) {
    const Q = ends.filter((q) => q.on === s).sort((a, b) => a.t - b.t), n = Q.length, foot = [s.at[0], 0, s.at[2]];
    foot[1] = -G.girth(n) - 0.12 * _lbLen2(foot[0], foot[2]);
    const pts = [foot], rs = [1.2 * G.girth(n)], leafy = (a, b, on) => {
      if (b[1] > G.bare) G.shoots.push({ a: a[1] < G.bare ? _lbAdd(a, _lbAdd(b, a, -1), (G.bare - a[1]) / (b[1] - a[1])) : a, b, on, short: G.P.sprig ? WOODY_SHORT * G.P.sprig.h * G.P.gain : 0 });
    };
    Q.forEach((q, i) => {
      if (i === n - 1) { pts.push(q.b); rs.push(0.25 * G.girth(1)); if (n > 1) leafy(pts[pts.length - 2], q.b, false); return; }
      const p = _hbOn(s, q.t), r = G.girth(n - i);
      pts.push(p); rs.push(Math.min(rs[rs.length - 1], r));
      const to = _lbUnit(_lbAdd(q.b, p, -1)), own = [p], os = [Math.min(1.1 * G.girth(1), rs[rs.length - 1])];
      _hbBend(own, os, p, _hbTurn(to, _lbUnit(_lbMix(to, q.d, 2, -1)), 1, 0.3), q.b, q.d, 0.25 * G.girth(1), 2);
      for (let k = 1; k < own.length; k++) leafy(own[k - 1], own[k], k < own.length - 1);
      _hbWood(G, own, os);
    });
    _hbWood(G, pts, rs);
  }
}

// An end (`run`, how far it has run past the rest) moved in to where the plant is
// recorded to reach, by the leaves at its tip and by those half way along it,
// which stand to its sides (a brush's lean out of its shoot, `G.aside`, to its very
// tip, and `G.past` is how far past its twig they reach); and off the ground. In a tall crown few need it. A
// body is shrunk to fit whatever stands out of it, which in a shrub a metre high
// was a fifth: a dome came out as a peak on a skirt.
function _hbWithin(G, q) {
  const { H, R } = G.P, { b, d } = q, h = G.leafy, r = _lbLen2(b[0], b[2]), flat = _lbLen2(d[0], d[2]);
  const low = _wdClamp(1 - b[1] / (0.6 * h), 0, 1), tip = h * (G.past || 1), k = tip * (flat + (1 - flat) * low) / Math.max(1e-6, flat);        // (a low one's leaves lie level: `_spLie`)
  const out = Math.max(_lbLen2(b[0] + k * d[0], b[2] + k * d[2]) + (G.aside || 0) * h * Math.abs(d[1]), _lbLen2(b[0] + d[0] * h / 2, b[2] + d[2] * h / 2) + G.wide * Math.abs(d[1])) - 1.02 * R;
  const over = b[1] + Math.max(d[1] * tip, d[1] * h / 2 + G.wide * flat) - (q.run ? 1.07 : 1.03) * H;
  const f = out > 0 ? Math.max(0, 1 - out / Math.max(1e-6, r)) : 1;
  b[0] *= f; b[2] *= f; b[1] = Math.max(G.floor, b[1] - Math.max(0, over));
  return q;
}

// ── the branches ────────────────────────────────────────────────────────────

// The path from `a`, setting out along `d0`, to `b`, arriving along `d1`, as
// `k` more points of `pts`, thinning evenly to `r`.
function _hbBend(pts, rs, a, d0, b, d1, r, k) {
  const L = _hbLen(_lbAdd(b, a, -1)), r0 = rs[rs.length - 1];
  for (let j = 1; j <= k; j++) {
    const s = j / k, s2 = s * s, s3 = s2 * s, p = [0, 0, 0];
    for (let x = 0; x < 3; x++) {
      p[x] = (2 * s3 - 3 * s2 + 1) * a[x] + (s3 - 2 * s2 + s) * L * d0[x] + (3 * s2 - 2 * s3) * b[x] + (s3 - s2) * L * d1[x];
    }
    pts.push(p); rs.push(r0 + (r - r0) * s);
  }
}

// A round stem through `pts`, `rs` thick, its rings carried along it without a
// twist (`_crTube` turns each to the compass, which a stem that leans past 25
// degrees and back would wring).
function _hbTube(B, pts, rs, sides, shade) {
  const n = pts.length, base = B.pos.length / 3;
  let along = woodStart(B), u = null;                                 // 02f-bark.js
  for (let i = 0; i < n; i++) {
    const t = _lbUnit(_lbAdd(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)], -1));
    if (!u) u = _lbUnit(_lbCross(t, Math.abs(t[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0]));
    u = _lbUnit(_lbAdd(u, t, -_hbDot(u, t)));
    const v = _lbCross(t, u);
    if (i) along += woodGirths(pts[i - 1], pts[i], rs[i - 1], rs[i]);
    for (let k = 0; k < sides; k++) {
      const a = k * 6.2832 / sides, cs = Math.cos(a), sn = Math.sin(a), c = shade * (0.88 + 0.12 * cs);
      B.pos.push(pts[i][0] + (u[0] * cs + v[0] * sn) * rs[i], pts[i][1] + (u[1] * cs + v[1] * sn) * rs[i], pts[i][2] + (u[2] * cs + v[2] * sn) * rs[i]);
      B.col.push(c, c, c); B.wd.push(cs, sn, along, rs[i]);
    }
  }
  for (let i = 0; i < n - 1; i++) {
    for (let k = 0; k < sides; k++) {
      const a = base + i * sides + k, b = base + i * sides + (k + 1) % sides;
      B.idx.push(a, b, a + sides, b, b + sides, a + sides);
    }
  }
}

// `pts` with `cut` lengths where there was one, along a line that goes through
// every one of them without a corner. Only what is thicker than `limb`, and only
// where it bends: a triangle spent here is one less for a leaf.
function _hbCurve(pts, rs, cut, limb) {
  const n = pts.length, out = [pts[0]], os = [rs[0]], way = (a, b) => _lbUnit(_lbAdd(b, a, -1));
  const to = pts.map((p, i) => _lbUnit(_lbAdd(i ? way(pts[i - 1], p) : [0, 0, 0], i < n - 1 ? way(p, pts[i + 1]) : [0, 0, 0], 1)));
  for (let i = 1; i < n; i++) {
    const a = pts[i - 1], b = pts[i];
    if (rs[i] < limb || _hbDot(to[i - 1], to[i]) >= 0.98) { out.push(b); os.push(rs[i]); continue; }
    // (The harder it has to turn the less it swings wide of the straight line: short, sharp ones came out as hooks.)
    const go = way(a, b), ease = (t) => _lbMix(t, t, Math.pow(_wdClamp(_hbDot(t, go), 0, 1), 2), 0);
    _hbBend(out, os, a, ease(to[i - 1]), b, ease(to[i]), rs[i], cut);
  }
  return [out, os];
}

// One axis's wood: round while it is thick enough to be seen round, then a
// strip that faces the eye (02f-bark.js).
function _hbWood(G, pts, rs) {
  const shade = 0.6 + 0.32 * _wdClamp(pts[pts.length - 1][1] / G.P.H, 0, 1), end = G.P.sprig, m1 = pts.length - 1;
  // Its last leaves are a picture, twig and all, that starts short of its end
  // (`_woodyLeaves`): there the wood stops, or the twig is two side by side (V4.76).
  if (end) {
    const k = Math.max(0.15, 1 - (WOODY_SHORT - 0.02) * end.h * G.P.gain / Math.max(1e-6, _hbLen(_lbAdd(pts[m1], pts[m1 - 1], -1))));
    pts = [...pts.slice(0, m1), _lbMix(pts[m1 - 1], pts[m1], 1 - k, k)];
    rs = [...rs.slice(0, m1), rs[m1 - 1]];
  }
  let i = 0;
  while (i < pts.length && rs[i] >= G.tube) i++;
  if (i > 1) {
    const m = Math.min(pts.length, i + 1), r = rs[0];
    _hbTube(G.S, pts.slice(0, m), rs.slice(0, m), r > 0.09 ? 12 : r > 0.04 ? 9 : r > 0.018 ? 6 : r > 0.009 ? 5 : 4, shade);
    i = m - 1;
  } else i = 0;
  for (let from = i; i < pts.length - 1; i++) {
    // (The first after a round length starts a little inside it.)
    const a = i === from && i ? _lbAdd(pts[i], _lbUnit(_lbAdd(pts[i - 1], pts[i], -1)), rs[i]) : pts[i];
    woodStrip(G.S, a, pts[i + 1], rs[i], rs[i + 1], shade);
  }
  if (G.canes) for (let k = 0; k < pts.length - 1; k++) if (rs[k] > G.thorny * G.twig) G.canes.push({ a: pts[k], b: pts[k + 1], ra: rs[k], rb: rs[k + 1] });    // for its prickles (22e-woodybark.js)
}

// `q`, brought back inside the outline if it has wandered out of it.
function _hbInside(G, q) {
  const { H, R } = G.P, r = _lbLen2(q[0], q[2]), most = 0.92 * R * Math.max(0.25, G.env(_wdClamp(q[1] / H, 0, 1)) || 0);
  if (r > most) { q[0] *= most / r; q[2] *= most / r; }
}

// The direction `a` turned toward `b`, `share` of the way and by no more than `most`.
function _hbTurn(a, b, share, most) {
  const c = _wdClamp(_hbDot(a, b), -1, 1), s = Math.min(share * Math.acos(c), most), n = _lbAdd(b, a, -c);
  if (s < 1e-4 || _hbLen(n) < 1e-6) return a;
  return _lbUnit(_lbMix(a, _lbUnit(n), Math.cos(s), Math.sin(s)));
}

const _hbMid = (Q) => {
  const c = [0, 0, 0];
  for (const q of Q) { c[0] += q.b[0]; c[1] += q.b[1]; c[2] += q.b[2]; }
  return [c[0] / Q.length, c[1] / Q.length, c[2] / Q.length];
};

// The ends `Q` seen from `at` along `d`, shared between the arm that leaves
// and what goes on: cut across the way they are most spread. Returns the arms
// as [ends, which way it lies across `d`], the first the one that goes on.
function _hbPart(G, Q, at, d, share, pair) {
  const u = _lbUnit(_lbCross(d, Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), w = _lbCross(d, u);
  const v = Q.map((q) => { const e = _lbUnit(_lbAdd(q.b, at, -1)); return [_hbDot(e, u), _hbDot(e, w), q]; });
  let mu = 0, mw = 0, uu = 0, ww = 0, uw = 0;
  for (const e of v) { mu += e[0] / v.length; mw += e[1] / v.length; }
  for (const e of v) { uu += (e[0] - mu) ** 2; ww += (e[1] - mw) ** 2; uw += (e[0] - mu) * (e[1] - mw); }
  const f = 0.5 * Math.atan2(2 * uw, uu - ww) + (G.rng() - 0.5) * 0.5, cs = Math.cos(f), sn = Math.sin(f), e = _lbMix(u, w, cs, sn);
  v.sort((x, y) => (x[0] - y[0]) * cs + (x[1] - y[1]) * sn);
  const n = v.length, k = _wdClamp(Math.round(n * share), 1, n - 1), of = (l) => l.map((x) => x[2]);
  if (pair && n > 3 && k >= 2) {
    const h = k >> 1;
    return [[of(v.slice(h, n - h)), null], [of(v.slice(n - h)), e], [of(v.slice(0, h)), _lbMix(e, e, -1, 0)]];
  }
  // The arm is whichever side leaves the rest more nearly ahead.
  const off = (l) => _lbLen2(l.reduce((s, x) => s + x[0], 0), l.reduce((s, x) => s + x[1], 0)) / l.length;
  const high = v.slice(n - k), low = v.slice(0, k), hi = off(v.slice(0, n - k)) <= off(v.slice(k));
  return hi ? [[of(v.slice(0, n - k)), null], [of(high), e]] : [[of(v.slice(k)), null], [of(low), _lbMix(e, e, -1, 0)]];
}

// What one arm carries, drawn together about its own middle and moved out or in
// along the arm, by how large a part of what forked it is.
function _hbGather(G, hb, Q, at, part) {
  if (Q.length < 3) return;
  const m = _hbMid(Q), k = hb.clump * Math.min(1, 2 - 2 * part);
  let wide = 0;
  for (const q of Q) wide += _hbLen(_lbAdd(q.b, m, -1)) / Q.length;
  const o = _lbUnit(_lbAdd(m, at, -1)), j = hb.jut * wide * (2 * G.rng() - 1) * Math.min(1, 2 - 2 * part);
  for (const q of Q) for (let x = 0; x < 3; x++) q.b[x] += (m[x] - q.b[x]) * k + o[x] * j;
  for (const q of Q) _hbWithin(G, q);
}

// One stem or limb from `at` along `d` that ends in the leafy ends `Q`, with
// everything it carries, a little swollen where it starts; `most`, how thick
// what it leaves lets it be.
// Where a length of a limb ends, brought round to within HABIT_ELBOW (radians) of
// the way the last one went. A crooked limb has elbows, and does not come back
// on itself: an arm that left its limb downward for ends that were above it was
// a V hanging in the crown (V5.02).
function _hbElbow(pts, end) {
  const n = pts.length;
  if (n < 2) return;
  const was = _lbUnit(_lbAdd(pts[n - 1], pts[n - 2], -1)), v = _lbAdd(end, pts[n - 1], -1), d = _lbUnit(v);
  if (_hbDot(was, d) < Math.cos(HABIT_ELBOW)) _lbAdd(pts[n - 1], _hbTurn(was, d, 1, HABIT_ELBOW), _hbLen(v)).forEach((x, i) => { end[i] = x; });
}

function _hbAxis(G, hb, at, d, Q, most, root) {
  const { H } = G.P, rng = G.rng, much = Math.log(Math.max(2, Q.length)), todo = [{ at, d, Q, first: hb.first, most, root }];
  while (todo.length) {
    const x = todo.pop(), r0 = Math.min(x.most || 9, (x.first ? 1.2 : 1) * G.girth(x.Q.length)), pts = x.root ? [x.root, x.at] : [x.at], rs = pts.map(() => r0), few = pts.map(() => 0);
    let here = x.at, dir = x.d, set = x.Q, first = x.first;
    while (set.length > 1) {
      const lv = Math.log(set.length) / much, c = _hbMid(set), to = _lbAdd(c, here, -1), far = Math.max(1e-3, _hbLen(to));
      if (hb.arch) to[1] += hb.arch * far * (1 - lv);
      const f = first || hb.fork[1] + (hb.fork[0] - hb.fork[1]) * lv;
      // Toward the middle of its ends, and no further than the nearest of them:
      // a branch does not double back to what it has passed.
      const go = _hbTurn(dir, _lbUnit(to), 0.62, 1), near = set.map((q) => _hbDot(_lbAdd(q.b, here, -1), go)).sort((a, b) => a - b)[set.length >> 3];
      const run = Math.min(far * f * (0.72 + 0.56 * rng()), Math.max(0.12 * far, near - 0.6 * G.shoot));
      first = 0;
      const u = _lbUnit(_lbCross(go, Math.abs(go[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), w = _lbCross(go, u), a = rng() * 6.283;
      const side = _lbMix(u, w, Math.cos(a), Math.sin(a)), end = _lbAdd(_lbAdd(here, go, run), side, run * hb.crook * (0.5 + rng()));
      end[1] = Math.max(end[1], Math.min(here[1], 0.03 * H));
      if (hb.curve) _hbElbow(pts, end);
      _hbInside(G, end);
      const on = _lbUnit(_lbMix(go, _lbUnit(_lbAdd(c, end, -1)), 0.5, 0.5));
      const [rest, ...arms] = _hbPart(G, set, end, on, hb.share[1] + (hb.share[0] - hb.share[1]) * lv, hb.pair);
      for (const [ends] of [rest, ...arms]) _hbGather(G, hb, ends, end, ends.length / set.length);
      // (As thick at a fork as below it: it thins above, and so the arm's foot is inside it.)
      const r = Math.min(rs[rs.length - 1], G.girth(set.length)), k = rs[rs.length - 1] >= G.tube ? _wdClamp(Math.round(run / (0.07 * H)), 1, 3) : run > 0.12 * H ? 2 : 1;
      _hbBend(pts, rs, here, dir, end, on, r, k);
      while (few.length < pts.length) few.push(set.length);
      const th = hb.angle * (0.8 + 0.4 * rng());
      for (const [ends, e] of arms) todo.push({ at: end, d: _lbUnit(_lbMix(on, e, Math.cos(th), Math.sin(th))), Q: ends, first: 0 });
      const back = arms.length === 1 ? th * hb.part : 0;
      dir = back ? _lbUnit(_lbMix(on, arms[0][1], Math.cos(back), -Math.sin(back))) : on;
      here = end; set = rest[0];
    }
    // To its own end: a bend to where the leafy shoot starts, and the shoot,
    // which turns some of the way from how it was reached to where it points.
    const q = set[0], gap = _hbLen(_lbAdd(q.b, here, -1)), r1 = Math.min(rs[rs.length - 1], G.girth(1)), way = _hbTurn(dir, _lbUnit(_lbAdd(q.b, here, -1)), 1, 1);
    const b = _lbAdd(here, way, gap);
    if (hb.curve) _hbElbow(pts, b);
    b[1] = Math.max(b[1], Math.min(here[1], G.floor));
    // One that could not turn so far ends beside its place, and no further out for it: one shoot past
    // the outline has the whole crown drawn narrower to bring it in (a Water Birch, by a fifth).
    const out = _lbLen2(b[0], b[2]) / Math.max(1e-6, _lbLen2(q.b[0], q.b[2]), _lbLen2(here[0], here[2]));
    if (out > 1) { b[0] /= out; b[2] /= out; }
    if (gap > 1.7 * G.shoot) {
      const d = _hbTurn(way, q.d, 0.6, Math.min(0.8, 0.35 * (gap / G.shoot - 1))), a = _lbAdd(b, d, -G.shoot);
      a[1] = Math.max(a[1], Math.min(Math.max(here[1], 0), G.floor));                // (never under the ground on the way)
      _hbBend(pts, rs, here, dir, a, d, r1, gap > 0.1 * H + G.shoot ? 2 : 1);
    }
    pts.push(b); rs.push(r1 * 0.25);
    while (few.length < pts.length) few.push(1);
    // Leaves are on the young wood: all that carries one end, or two.
    // None below the first branch of one that stands on a bare foot.
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i];
      if (few[i] > 2 || b[1] <= G.bare) continue;
      G.shoots.push({ a: a[1] < G.bare ? _lbAdd(a, _lbAdd(b, a, -1), (G.bare - a[1]) / (b[1] - a[1])) : a, b, on: i < pts.length - 1, short: G.P.sprig ? WOODY_SHORT * G.P.sprig.h * G.P.gain : 0 });
    }
    _hbWood(G, ...(hb.curve && QUALITY > 1 ? _hbCurve(pts, rs, ...hb.curve) : [pts, rs]));
  }
}

// How thick wood is that carries `n` ends: a twig at one, and `r` at `many`.
// (Just planted it is all twigs, and thin ones: `young`, V4.99.)
function _hbGirth(twig, r, many, young, stout) {
  const few = young || 0, t = twig * (1 - 0.3 * few), all = Math.log(Math.max(2, many)), g = _wdClamp(Math.log(Math.max(1.5, r / t)) / all, 0.25 - 0.15 * few, 0.75 + 0.25 * (stout || 0));
  // (`stout`: the power is a half at the trunk, where a cross-section is shared out whole, and more toward the twigs: so it may be
  // more than the most a pipe has, or an elm of great girth and fine twigs had half its trunk at the Detail that gives it fewer.)
  const foot = g + (Math.min(g, 0.5) - g) * (stout || 0), end = 2 * g - foot;
  return (n) => { const l = Math.log(n); return t * Math.exp(l * (end + (foot - end) * l / (2 * all))); };
}

// To each of the lines ({at, d, w}: from a point, along a direction, `w` how
// much it reaches for) the ends nearest it, and no more than `most` to one.
function _hbDeal(ends, lines, most) {
  const sets = lines.map(() => []);
  for (const q of ends) {
    let best = 0, least = Infinity;
    lines.forEach((l, i) => {
      if (most && sets[i].length >= most) return;
      const v = _lbAdd(q.b, l.at, -1), s = Math.max(0, _hbDot(v, l.d)), off = _hbLen(_lbAdd(v, l.d, -s)) / l.w;
      if (off < least) { least = off; best = i; }
    });
    sets[best].push(q);
  }
  return sets;
}

// How long a leafy end is, how low one may be, how thick its twig, and how high
// a plant's leaves start (`bare`): what the rest of a body is worked out from.
function _hbSizes(G, low, bare) {
  const P = G.P, h = P.sprig ? P.sprig.h * P.gain : P.spray.h * P.L * P.gain, row = P.sprig && sprigRowFor(G.p);
  G.twig = 1.15 * (row && row.twig ? row.twig.r : 0.0014);
  G.wide = P.sprig ? P.gain * Math.max(...P.sprig.tiles.map((t) => (t.box[1] - t.box[0]) / 2)) : 0.4 * h;
  G.leafy = h;
  G.shoot = 0.85 * h; G.floor = Math.max(low, 0.02 * P.H + 0.12 * h); G.bare = bare;
  return h;
}

// A shrub's stems, from the ground (in place of 03d-woody.js `_woodyStems`), and
// a tree's that stands on several.
function _hbShrub(G, hb) {
  const P = G.P, rng = G.rng, { H, R } = P, N = _wdClamp(Math.round((P.trunks || P.stems) * (hb.stems || 1)), 1, WOODY_STEMS_MAX);
  if (hb.sky != null) P.faceUp = hb.sky;
  if (hb.roof) { const env = G.env; G.env = (t) => env(t) * Math.pow(_wdClamp((1 - t) / hb.roof, 0, 1), 1 / HABIT_ROOF); }
  const foot = (P.trunks ? P.base : P.clear) * H || 0, h = _hbSizes(G, foot && foot + 0.4 * G.P.gain * (P.sprig ? P.sprig.h : P.spray.h * P.L), foot);
  const many = Math.max(N * 2, Math.round(P.cards / (hb.per || HABIT_PER_END[P.trunks ? 'tree' : 'shrub'])));
  if (hb.brush) { G.aside = HABIT_ASIDE; G.past = 0.8; }
  const ends = _hbEnds(G, hb, many, h), rot = rng() * 6.283, lines = [];
  if (P.trunks) _hbStandOff(G, hb, ends, rot, 0.6 * H);          // (a fan of trunks had a ball of leaves among them, V5.46)
  // (What a row has over the estimate is an old plant's, as a tree's is, `trunkGirth`: out of its pot a sagebrush stood on trunks, V5.19.)
  const old = hb.thick > 1 ? 1 + (hb.thick - 1) * P.aged : hb.thick;
  const thick = old * WOODY_PIPE * Math.sqrt(R * H / N) * (1 - 0.35 * (P.young || 0));
  G.girth = _hbGirth(G.twig, _wdClamp(thick, 0.0015, 0.12), many / N, P.young);
  if (hb.roof || hb.brush) { P.wands = true; P.stand = hb.brush || 0; }
  if (hb.roof) { _hbWands(G, hb, ends); return; }
  for (let i = 0; i < N; i++) {
    const fr = Math.sqrt((i + (N < 6 ? 0.12 : 0.5)) / N), a = rot + i * 2.39996 + (rng() - 0.5) * 0.5, cs = Math.cos(a), sn = Math.sin(a);
    const at = [cs * R * hb.foot * fr, 0, sn * R * hb.foot * fr], out = 0.78 * R * G.env(0.68) * fr;
    lines.push({ at, d: _lbUnit([cs * out - at[0], 0.68 * H, sn * out - at[2]]), w: 1 + hb.uneven * (rng() * 1.6 - 0.8) });
  }
  // (A small shrub's few ends are all near its middle, and one stem as thick as a thumb had them all: V4.99.)
  _hbDeal(ends, lines, P.tier < 1 ? Math.ceil(1.3 * ends.length / N) : 0).forEach((Q, i) => {
    if (!Q.length) return;
    // Its foot is in the ground: by its own thickness, so that no edge of one
    // that leans is seen, and by a slope's fall from the middle of the plant.
    const l = lines[i];
    l.at[1] = -G.girth(Q.length) - 0.12 * _lbLen2(l.at[0], l.at[2]);
    _hbAxis(G, hb, l.at, _lbUnit([l.d[0], l.d[1] + hb.rise, l.d[2]]), Q);
  });
}

// The leafy ends under `top` that stand nearer the middle of a tree than its row's `off`: moved out to there.
function _hbStandOff(G, hb, ends, rot, top) {
  if (hb.off) for (const q of ends) {
    const r = _lbLen2(q.b[0], q.b[2]), least = hb.off * G.P.R * (0.75 + 0.5 * G.rng());
    if (r >= least || q.b[1] > top) continue;
    const u = r > 0.01 ? [q.b[0] / r, q.b[2] / r] : [Math.cos(rot), Math.sin(rot)];
    q.b[0] = u[0] * least; q.b[2] = u[1] * least;
  }
}

// A tree's trunks, the limbs off each and what those carry (in place of
// 03e-crowns.js `_crTrunks` and `_crLimbs`). A trunk is as thick at any height
// as the ends above it ask, so it thins at each limb it gives off.
function _hbTree(G, hb) {
  const P = G.P, rng = G.rng, { H, R } = P, N = P.trunks;
  if (N > 3) { _hbShrub(G, hb); return []; }
  // (A whip has few ends, and few limbs to bear them: 03e-crowns.js YOUNG_TREE.)
  const h = _hbSizes(G, (P.base - 0.05) * H, 0), many = Math.max(Math.round((24 - 16 * (P.young || 0)) * N), Math.round(P.cards / (hb.per || HABIT_PER_END.tree)));
  // (A trunk is as stout as the crown it bears is wide: under a slim one a great tree's was a snag with twigs on it.)
  const r0 = trunkGirth(P, hb.thick) * (hb.stout ? _wdClamp(R / (0.3 * H), 0.5, 1) : 1), ends = _hbEnds(G, hb, many, h), rot = rng() * 6.283, trunks = [];
  G.girth = _hbGirth(G.twig, r0 * (1 - hb.bole), many / N, 0, hb.stout);
  // Where the trunk ends, and where its first limb leaves it: one with no leader is divided by the time it is half grown.
  const apart = hb.split ? _wdClamp((P.tier - 0.15) / 0.4, 0, 1) : 0, top = hb.top + (apart ? (hb.split[1] - hb.top) * apart : 0);
  for (let i = 0; i < N; i++) {
    const a = rot + i * 6.283 / N + (rng() - 0.5) * 0.6, cs = Math.cos(a), sn = Math.sin(a), foot = N === 1 ? 0 : Math.min(0.1 * R, 0.14);
    const y1 = H * top * (N === 1 ? 1 : 0.92 + 0.12 * rng()), lean = N === 1 ? hb.sway * H * rng() : 0.42 * R, at = rng() * 6.283, pts = [];
    for (let k = 0; k <= 9; k++) {
      const t = k / 9, w = hb.sway * H * (Math.sin(4.2 * t + at) - Math.sin(at)), out = foot + lean * Math.pow(t, 1.3);
      pts.push([cs * out - sn * w, y1 * t, sn * out + cs * w]);
    }
    trunks.push({ pts, r: r0, y0: 0, y1 });
  }
  _hbStandOff(G, hb, ends, rot, H * top);
  const own = N === 1 ? [ends] : _hbDeal(ends, trunks.map((t) => { const A = _crAt(t.pts, 0.4); return { at: A, d: _lbUnit(_lbAdd(t.pts[9], A, -1)), w: 1 }; }));
  trunks.forEach((tr, i) => {
    const Q = own[i], M = Math.max(4, Math.round(hb.limbs * (0.5 + 0.5 * P.tier) * (1 - YOUNG_TREE.limbs * (P.young || 0)) / Math.sqrt(N))), turn = rng() * 6.283;
    const low = 0.97 * P.base * H * (1 - apart) + (apart && hb.split[0] * H * apart);
    const lines = [{ at: tr.pts[9], d: _crDir(tr.pts, 1), w: 1.15, t: 1 }];
    for (let j = 0; j < M; j++) {
      const f = (j + 0.5 + 0.7 * (rng() - 0.5)) / M, t = _wdClamp((low + (0.98 * tr.y1 - low) * f) / tr.y1, 0, 0.98);
      const a = turn + j * 2.39996 + 0.6 * (rng() - 0.5), e = hb.limb[0] + (hb.limb[1] - hb.limb[0]) * f + 0.3 * (rng() - 0.5);
      lines.push({ at: _crAt(tr.pts, t), d: [Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)], w: 1 + hb.uneven * (1.6 * rng() - 0.8), t, a });
    }
    let sets = _hbDeal(Q, lines);
    // (No arm of a trunk that divides carries a handful of twigs up a long bare pole: those go to the arms beside it.)
    while (apart > 0.5 && lines.length > 4) {
      let j = 1;
      for (let k = 2; k < lines.length; k++) if (sets[k].length < sets[j].length) j = k;
      if (sets[j].length > 0.55 * Q.length / lines.length) break;
      lines.splice(j, 1); sets = _hbDeal(Q, lines);
    }
    const rs = [];
    for (let k = 0; k <= 24; k++) {
      const t = k / 24, bare = lines.length > 1 ? lines[1].t : 0.5;
      let n = 0;
      lines.forEach((l, j) => { n += sets[j].length * _wdClamp((l.t - t) * 24 + 1, 0, 1); });
      rs.push(G.girth(Math.max(1, n)) * (1 + (1 / (1 - hb.bole) - 1) * _wdClamp(1 - t / bare, 0, 1)));
    }
    tr.at = (t) => { const x = _wdClamp(t, 0, 1) * 24, k = Math.min(23, Math.floor(x)); return rs[k] + (rs[k + 1] - rs[k]) * (x - k); };
    tr.r = rs[0];
    _crTrunk(G, tr.pts, tr.r, true, tr.at);                          // 03e-crowns.js
    lines.forEach((l, j) => {
      if (!sets[j].length) return;
      const r = Math.min(G.girth(sets[j].length), (j ? 0.7 : 1) * tr.at(l.t));
      if (j && G.joints) G.joints.push({ tr, t: l.t, a: l.a, r });     // for its bark (22e-woodybark.js)
      // An arm of a trunk that divides is part of it to its edge (from the middle, the trunk had a waist below its arms), and
      // comes out of its side from lower down, where it is whole.
      const foot = Math.max(0, l.t - 0.12), edge = j && apart ? 0.9 * Math.max(0, tr.at(foot) - r) : 0, out = edge && [Math.cos(l.a), 0, Math.sin(l.a)];
      _hbAxis(G, hb, edge ? _lbAdd(l.at, out, edge) : l.at, l.d, sets[j], r, edge && _lbAdd(_crAt(tr.pts, foot), out, edge));
    });
  });
  return trunks;
}

window.woodyHabitFor = woodyHabitFor;
window.woodyHabitKey = woodyHabitKey;

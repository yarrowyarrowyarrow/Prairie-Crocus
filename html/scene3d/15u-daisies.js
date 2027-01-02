// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Yellow daisies, made by hand: two large (V4.51), two bushy (V4.74) and
//    those of V4.82, F369 ─────────────────────────────────────────────────────
//
// Stiff sunflower (*Helianthus pauciflorus*) and blanketflower (*Gaillardia
// aristata*): one large head to a stem, broad rays round a disc that is most
// of what the flower is. The owner, on the reference page, 21 December 2026,
// of the sunflower: *"Petal shape should be oval not triangle. Foliage is
// more modest in real life than represented with individual leaves coming
// off the stem."* The blanketflower has no note; colour, habit and leaves are
// ticked as wrong.
//
// One model with two sets of numbers (KINDS), built on 15j-byhand.js's pen
// from the photographs the owner picked (iNaturalist photo ids):
//
//   * **stiff sunflower** (416803063, 546742628, 231268119, 443435308): a
//     dozen to sixteen golden rays, each a broad oval drawn to a short point
//     and lined along its length; a dark red-brown disc, its outer florets
//     open and dusted yellow; a tight cup of dark-edged scales under it, a
//     scaled ball in bud and in seed (444717484). One head on a long bare
//     red stem; the leaves (526866852, 233173681) are in opposite pairs, grey
//     green and stiff, and all in the stem's lower half;
//   * **blanketflower** (47584005, 468044913, 250498658): the wild form, its
//     rays yellow to the foot with only a touch of red there (not the
//     garden's red-banded one), each a wedge with three teeth at its end; a
//     large domed disc, red at the rim and yellow-green in the middle while
//     young, all red later; the rays fall and the dome becomes a grey fuzzy
//     ball (567201304, 702912120). A clump of leaning hairy stems over long
//     grey-green leaves at the ground (541614305).
//
// **Two bushy ones** (V4.74), in 38% and 30% of the plans, which the owner has
// not reviewed. Each stem forks into leafy branches with a head at the end of
// each (`boughs`), so a plant carries fifty to eighty:
//
//   * **gumweed** (*Grindelia squarrosa*; 88114065, 427329952, 24795860,
//     298683840): what makes it itself is under the flower and in the bud, a
//     ball of narrow green scales, each curled back at its tip like a hook and
//     shining with gum (`hooks`); over it two dozen or more narrow rays round a
//     flat disc. The leaves are blunt, toothed all round and clasp the stem;
//     the stems pale, or red. In winter (104052476) the brown heads stand on
//     stiff forked stems with their hooks still on;
//   * **hairy golden aster** (*Heterotheca villosa*), to which the owner came
//     back (V4.77): *"FLowers should be lower to the ground in terms of
//     structure"*, and ticked its petals, centre, cluster, place, leaves and
//     habit. From the photographs they picked (292201739, 46564626, 327161455,
//     575326130, 300264681): stems that lie out and turn up at their ends, in a
//     low sprawling mound, crowded with small grey leaves, soft with hair; a
//     head just over the leaves at the end of every short side branch, so that
//     they stand at every height from the ground to the top and never on bare
//     stalks above it (`reach`); eleven to fourteen strap rays, clear of each
//     other and round at the end, round a small orange disc; in seed a tan ball
//     of down (327161455), and once that has blown a pale star (`star`): the
//     empty cup's bracts, spread flat.
//
// **V4.82's**, which the owner has not reviewed:
//
//   * **Nuttall's sunflower** (*Helianthus nuttallii*). 468854780: fifteen rays 27 mm
//     by 6, drawn to a point at both ends, two creases along each, clear of each other
//     from a third of the way out; the disc a quarter of the head's 7 cm, gold-brown.
//     231046496: five heads at a stem's top, each on a stalk of its own, looking out
//     and up; the old ones' rays crisp and orange. 539790843: the bud, a green dome in
//     a double ring of thin bracts, their ends curled. 52790856: the clump, straight
//     red-brown or straw stems with a lance of a leaf every four or five centimetres,
//     arching over and rolled on its stalk, the lowest withered. 319006749: the head in
//     seed, a ball 25 mm across, black-brown and rough with chaff. 417267163: a lone
//     plant, forked at its top and nowhere below. Estimated: how many stems (eleven), how
//     many heads to each (four). Not drawn: a leaf's small teeth, the stems' hairs.
//     In flower 52,000 triangles: the heads 34,000 (an open one 980), the leaves 14,000;
//   * **meadow arnica** (*Arnica fulgens*). 609843116: a head 5 cm across, ten rays 15 mm
//     by 6.5, widest past their middle, blunt with three round teeth; the disc a third of
//     the head, some ninety orange florets each an open cup of five points. 296241085:
//     fifteen longer rays; a deep hairy green cup; a pale stem in white wool. 253691400:
//     one head to a stem, looking out and up; three pairs of leaves, the first at the foot,
//     the last half way up and small; old rays shrivelled and orange. 369008759: crowns of
//     six to eight straps, 10 cm by 1.7, arched, three nerves along each (`tuft`).
//     250776133: older heads, the disc half a ball. No photograph here shows it in seed:
//     its tawny brush is an estimate from its kin's, and so are how many stems (seven),
//     how many crowns (eleven) and the winter. In flower 13,000 triangles; an open head
//     1,600, half of it florets;
//   * **leafy arnica** (*Arnica chamissonis*). 438586: heads of 4 cm, twelve to fourteen
//     short rays nearly half as wide as long, round-ended, lined; a disc two fifths of the
//     head, a tangle of gold curls over dark brown (`curls`). 463042446: the head from the
//     side, its cup green, hairs standing straight out of it and of the thick stalk.
//     416801914: eight heads of every age, the cup as deep as it is wide and ribbed; the
//     rays withering orange and hanging on, the disc a stiff brown brush (`disc2`). 415635806:
//     pairs straight across, each a quarter turn on, no stalk, a third as wide as long,
//     grey-green, their nerves running along them; joints half a leaf apart. 43863915: five
//     such pairs, held up; two to five heads to a stem. 605577100, 438585: the heads close
//     together at the top, over a bed of leaves. Estimated: how many stems (twelve, as the
//     catalogue has it), four heads to each, the low leaves between them, the brush in seed
//     and the winter. Not drawn: a leaf's small teeth and white edge. In flower 53,000
//     triangles: the heads 39,000 (an open one 1,320), the leaves 9,000;
//   * **pale agoseris** (*Agoseris glauca*), whose head is all rays and no disc (`straps`).
//     702501094: some sixty of them, square at the end with five small teeth, at every
//     angle from a little back to upright, the innermost short and curled in like hooks;
//     ochre wires of styles past them; a thick bare stem. 307395109, 612876367: younger
//     and older heads, thirty and forty-five rays, the cup pale and narrow. 23945020: the
//     plant from above, a tuft of eighty and more straps 11 cm by 0.8, a head to a stem,
//     the stems leaning out all round, green with a flower and red-brown with seed
//     (`stemC`). 139000241, 294899958: broader leaves, grey, waved, with a pale midrib.
//     21879254: the seed head, its bracts turned right back, each stout brown seed under
//     its own brush of white silk 17 mm long, a ball of 45 mm. Its leaf looks three ways in
//     these photographs; the model's is narrow like 23945020's and grey like 139000241's.
//     Estimated: how many stems (nine; the catalogue has four, that photograph some
//     eighteen), how fast the balls blow, the winter. In flower 17,000 triangles: an open
//     head 2,660, the leaves 2,400;
//   * **narrow-leaved hawkweed** (*Hieracium umbellatum*). 435335920: a head of 2.5 cm, an
//     outer ring of seventeen to twenty straps with five sharp teeth, shorter ones within to
//     a deeper gold middle, forty or so in all; and old heads, grey buttons, their scales
//     rolled back like rams' horns (`roll`). 546140873: a fuller head; a bud of black-green
//     scales, the lowest standing off. 461542745: a stem's top, three or four branches each
//     forked again, sixteen heads, few of them open at once and most of those half shut
//     (`gape`), the withered ones orange and white. 269112160: leaves crowded all round the
//     stem, a fifth as wide as long, a few low teeth, a pale midrib. 9801141: the seed head,
//     dirty cream, close, dark seeds in its middle, hardly smaller than the flower.
//     Estimated: how many stems (seven), leaves to each (twenty-eight), how many of its
//     balls have blown (two in five, all by winter). In flower 58,000 triangles: the
//     heads 45,000 (an open one 1,040), the leaves 10,000.
//
// **V5.15's** (F501), which stands in the mountain walk:
//
//   * **heart-leaved arnica** (*Arnica cordifolia*). 206714854: eight broad rays 24 mm by
//     8, creased along, a point or two at the end, clear of each other round a small high
//     disc of curled gold florets a quarter of the head across. 204997848: ten of them.
//     131594066: the leaf, a heart 62 mm by 47 with a deep notch and a dozen small teeth a
//     side, its veins sunk, on a hairy stalk. 106668014: a lone thin stem, two pairs of
//     hearts in its lowest quarter and a tiny pair at two thirds; the head in seed a pale
//     brush. 112614913: a colony of leaves only, hearts as broad as long, lapped and nearly
//     level (`hearts`). 521152902: old plants under pines, three pairs up a stem, the brush
//     grey-white. Estimated: how many stems (four) and leaf crowns (seven), the winter.
//
// **Through the year**, each from the months recorded for it: the leaves;
// buds; the heads opening over weeks, so buds, open heads and spent ones
// stand together; seed; the dry stems holding their heads through the winter.
//
// Estimates, stated (P9): the stems (the catalogue's: five and eight), the
// florets drawn on a disc (40 of several hundred), how far a ray droops, and
// every colour here, read off the photographs by eye and by the owner's
// clicks: the catalogue's orange for the blanketflower is the garden form's.
// For the two of V4.74: gumweed's stems (five) and branches (eight to a stem,
// which make the catalogue's forty, each with a side shoot), the hooks drawn
// on a head (about forty, of a hundred), the golden aster's stems (two dozen)
// and branches (four to each), how many of its seed heads have blown (half),
// and their colours.

(function () {
  // `ray`: its length (m), its width as a share of that, where it is widest,
  // how blunt its end, its teeth; `blunt`, how wide it still is at its very end,
  // where that is round and not drawn to a point. `disc`: radius (m) and how far it domes.
  // `leaves`: nodes (whole, light), from and to up the stem, leaves a node,
  // a leaf's length as a share of the height, its width as a share of that.
  // `low`: how much shorter its outermost stems are, for a plant that is a mound.
  // `deep`: how tall the cup under a head is, in radii of its disc. `down`: how
  // long the down of a head in seed.
  // `boughs`: a stem's branches (whole, light), where on it they leave, how far
  // they lean, their leaves, and their own side `twigs` (whole, light); `reach`,
  // how much of the way to the stem's top each climbs (nearly all of it, unsaid).
  // `star`: the colour of a head whose seed has blown.
  // `hooks`: rows of curled scales on an open head's cup and on a bud, how many
  // to a row, their length in disc radii.
  // Of V4.82: a ray's `folds`, how dark the two creases along it are, on `cols` strips;
  // `loose`, how unevenly they stand; `cups`: a disc drawn floret by floret, how many,
  // how tall one is, how wide (of its share) and, where its five lobes are drawn, how deep
  // they are cut, `curls` how many curled styles lie over each, `old` the least of it
  // open; `thin`: narrow bracts under a head and round a bud, how many, how long and how
  // wide (disc radii), how far off the stem they lean and how far their ends curl back;
  // `swell`: how much wider than its disc a head in seed is; `nod`: how far a head turns
  // out from its stem; `pale`: the colour of two stems in five; `stages`: its own shares
  // of `STAGES`; a leaf's `lean` off the stem, `droop` and `rows`, how far it may
  // `roll` on its stalk, and `taper`, how much shorter the highest are; `pairs`: leaves
  // straight across from each other, how many pairs, from and to, under the single ones;
  // `dead`: how many hang
  // withered at a stem's foot once it flowers; `fall`, how much shorter each pair is up the
  // stem; `veins`, 'par' where the nerves run along it. `tuft`: crowns of leaves at the
  // ground, how many (whole, light), leaves to each, how far out, how steeply they rise.
  // `hearts`: heart-shaped leaves on stalks: `crowns` of them at the ground (whole, light), leaves `per` crown, how far `out`,
  // their stalk's and blade's length; and `pairs` up a stem, [how high, blade, stalk], each a quarter turn on; `blade`, their
  // outline: an oval set forward of the stalk's end (`off`, `long`, `half` its width), broader low down (`egg`), drawn out at the
  // tip (`point`), notched straight back (`notch`), its teeth a side and their depth, its lift at the edges, its tip's fall.
  // `wool`: locks lying up a stem, all round it, or, by `stand`, how far they stand off it
  // and how long (of that); `fur`: hairs on a cup, how many, how long; `spent`: the colour
  // of a withered ray, `disc2` of the brush its disc is then;
  // A head that is all rays: `rings`, the outermost first, [how many straps, how long (of
  // `ray.len`), how far each leans from the head's axis, how it bends (up, or back)];
  // `cut`: how many of them end in teeth (three, unsaid); `less`: how much narrower each is
  // than the one outside it; `style`: the colour of the styles among them, and of the
  // `knot` of short points in the middle, how many;
  // `gape`: the least they open; `styles`: how many stand among them, from and to what
  // lean, how long; `roll`: how far the empty cup's scales roll back; `scales`: the
  // cup's, [rows, to a row, how far their tips stand off]; `clock`: the ball in seed, how
  // many (whole, light), its radius (m), the share of it that is bare seed, how wide each
  // brush is, how many are blown in seed and in winter; `pip`: a seed's colour. `slim`: how
  // much thinner a stem is at its top; `stemC`: its colour once its head is in seed; a
  // leaf's `wave`, how far its edges rise and fall.

  // `tooth`: how long a ray's teeth are, of its length, where its end is `blunt`.
  const KINDS = {
    'helianthus pauciflorus': {
      green: '#6f9066', stems: [5, 4, 3], out: 0.3, lean: 0.06, thick: 0.0034, stemA: '#7c4848', stemB: '#86975e',
      rays: [12, 5], ray: { len: 0.033, wide: 0.36, peak: 0.5, tip: 0.95, teeth: 0 }, ray0: '#efb012', ray1: '#f7d23a', foot: '',
      disc: { rad: 0.0095, dome: 0.55 }, disc0: '#d7a01e', disc1: '#2c100e', cup: '#4c5236', ball: '#5a3c34',
      leaves: { n: [5, 3], from: 0.08, to: 0.52, per: 2, len: 0.085, wide: 0.24, teeth: 0 }, basal: 0, seed: '#3b2b22', fuzzy: false },
    'gaillardia aristata': {
      green: '#8fa582', stems: [8, 7, 5], out: 0.16, lean: 0.3, thick: 0.002, stemA: '#8d9a76', stemB: '#9aa784', wool: 110, stand: [0.95, 0.2],
      rays: [12, 5], ray: { len: 0.022, wide: 0.5, peak: 0.84, tip: 0.3, teeth: 3 }, ray0: '#f2b616', ray1: '#f6d430', foot: '#b5381c',
      disc: { rad: 0.012, dome: 0.9 }, disc0: '#b1341c', disc1: '#c8b53c', cup: '#8a9a72', ball: '#8c9a70',
      leaves: { n: [3, 2], from: 0.1, to: 0.5, per: 1, len: 0.11, wide: 0.2, teeth: 2 }, basal: 9, seed: '#b9b5a8', fuzzy: true, back: true },
    'grindelia squarrosa': {
      green: '#7fa066', stems: [5, 5, 3], out: 0.13, lean: 0.27, thick: 0.0026, stemA: '#8b5b4b', stemB: '#b9b184',
      rays: [24, 10], ray: { len: 0.0105, wide: 0.24, peak: 0.6, tip: 0.5, teeth: 0, rows: 3 }, ray0: '#efb000', ray1: '#f8d00c', foot: '',
      disc: { rad: 0.0062, dome: 0.3, florets: 24 }, disc0: '#dca01a', disc1: '#c8a92c', cup: '#93b04e', ball: '#a9c65c',
      deep: 1.25, hooks: { rows: [3, 5], per: 13, len: 1 },
      boughs: { n: [8, 3], from: 0.3, to: 0.93, lean: 0.64, leaves: [10, 2], twigs: [1, 0], shoot: 5 },
      leaves: { n: [26, 6], from: 0.03, to: 0.95, per: 1, len: 0.075, most: 0.046, wide: 0.36, teeth: 8, peak: 0.55, foot: 0.75, tip: 0.8, stalk: 0 },
      basal: 0, seed: '#7a5636', dry: '#6b5644', fuzzy: false },
    'heterotheca villosa': {
      green: '#92a27c', stems: [21, 20, 7], out: 0.18, lean: 0.95, low: 0.36, thick: 0.0015, stemA: '#8b775b', stemB: '#a8b194',
      rays: [11, 4], ray: { len: 0.0104, wide: 0.27, peak: 0.66, tip: 0.42, teeth: 0, rows: 3, blunt: 0.62 }, ray0: '#f1b400', ray1: '#f9d40a', foot: '',
      disc: { rad: 0.0036, dome: 0.6, florets: 14, tall: 1.9 }, disc0: '#e6a51c', disc1: '#cd9320', cup: '#9caa82', ball: '#a4b189',
      deep: 1.7, down: 2.3, star: '#e3dac8', dry: '#8f7a5c', boughs: { n: [4, 2], from: 0.26, to: 0.92, lean: 0.6, reach: 0.42, leaves: [9, 2] },
      leaves: { n: [42, 8], from: 0.02, to: 0.985, per: 1, len: 0.075, most: 0.033, wide: 0.4, teeth: 0, peak: 0.55, foot: 0.4, tip: 0.9, stalk: 0.05 },
      basal: 0, seed: '#dac9a8', fuzzy: true },
    'helianthus nuttallii': {
      green: '#76963f', stems: [11, 10, 5], out: 0.27, lean: 0.07, thick: 0.0046, stemA: '#a27d70', stemB: '#a9ae62', pale: '#c4b48c',
      rays: [13, 6], ray: { len: 0.028, wide: 0.225, peak: 0.5, tip: 0.9, teeth: 0, rows: 4, cols: 4, folds: 0.34, loose: 0.8 }, ray0: '#f0b80e', ray1: '#f9d92c', foot: '',
      disc: { rad: 0.0084, dome: 0.4, cups: [66, 0.2, 1.25] }, disc0: '#e8ab20', disc1: '#7c5014', cup: '#76903f', ball: '#8aa045',
      thin: [15, 1.35, 0.26, 1.35, 0.5], swell: 1.4, nod: 0.5, stages: { full: [0.05, 0.55, 0.2, 0.2] },
      boughs: { n: [3, 1], from: 0.89, to: 0.97, lean: 0.7, reach: 0.7, leaves: [2, 1] },
      leaves: { n: [23, 9], from: 0.4, to: 0.96, per: 1, len: 0.078, most: 0.155, wide: 0.165, teeth: 0, peak: 0.36, foot: 0.3, tip: 1.05, stalk: 0.06, lean: 0.95, droop: 1.3, roll: 1.25, taper: 0.25, rows: 6, pairs: [10, 0.07, 0.39], dead: 6 },
      basal: 0, seed: '#3f3127', dry: '#75604c', fuzzy: false },
    'arnica fulgens': {
      green: '#6d9049', stems: [7, 6, 4], out: 0.27, lean: 0.14, thick: 0.0017, stemA: '#8fa865', stemB: '#b3c38a', wool: 46,
      rays: [10, 6], ray: { len: 0.0178, wide: 0.39, peak: 0.55, tip: 0.5, teeth: 3, tooth: 0.12, rows: 5, cols: 4, folds: 0.14, blunt: 0.6, loose: 0.7 }, ray0: '#eda600', ray1: '#f8c60c', foot: '',
      disc: { rad: 0.0086, dome: 0.5, cups: [92, 0.17, 1.75, 0.55] }, disc0: '#ffc247', disc1: '#d07c16', cup: '#71904b', ball: '#7f9c55', spent: '#cc8a3c',
      deep: 0.95, down: 1.75, nod: 0.6, stages: { flower: [0.6, 0.4, 0, 0] },
      leaves: { n: [0, 0], from: 0.5, to: 0.6, per: 1, len: 0.2, most: 0.095, wide: 0.19, teeth: 0, peak: 0.45, foot: 0.55, tip: 0.8, stalk: 0, lean: 1, droop: 0.2, rows: 5, veins: 'par', pairs: [3, 0.05, 0.5], fall: 1.05 },
      tuft: { n: [11, 5], per: [7, 5], out: 0.36, len: 0.115, wide: 0.17, stalk: 0.14, el: [0.55, 0.75], droop: 0.8 },
      basal: 0, seed: '#d9c59b', dry: '#87705a', fuzzy: true },
    'arnica chamissonis': {
      green: '#7a9a62', stems: [12, 11, 5], out: 0.33, lean: 0.12, thick: 0.0019, stemA: '#93a56c', stemB: '#a3b678', wool: 150, stand: [0.95, 0.17],
      rays: [10, 5], ray: { len: 0.0138, wide: 0.44, peak: 0.6, tip: 0.5, teeth: 3, tooth: 0.055, rows: 4, cols: 4, folds: 0.13, blunt: 0.56, loose: 0.8 }, ray0: '#e9b200', ray1: '#f6cc0c', foot: '',
      disc: { rad: 0.0076, dome: 0.45, cups: [80, 0.2, 1.05], curls: 3, old: 0.62 }, disc0: '#e0ad28', disc1: '#5e370c', disc2: '#c9a87c', cup: '#92ab58', ball: '#94a764', spent: '#d9973a',
      deep: 1.75, fur: [40, 0.002], down: 1.6, nod: 0.6,
      boughs: { n: [3, 1], from: 0.74, to: 0.92, lean: 0.55, reach: 0.7, leaves: [2, 1] },
      leaves: { n: [0, 0], from: 0.5, to: 0.6, per: 1, len: 0.14, most: 0.1, wide: 0.35, teeth: 0, peak: 0.4, foot: 0.62, tip: 0.9, stalk: 0, lean: 0.8, droop: 0.35, rows: 8, veins: 'par', pairs: [7, 0.05, 0.8], fall: 0.62 },
      tuft: { n: [10, 4], per: [4, 3], out: 0.42, len: 0.1, wide: 0.3, stalk: 0.12, el: [0.75, 0.6], droop: 0.6 },
      basal: 0, seed: '#d2b48a', dry: '#857052', fuzzy: true },
    'arnica cordifolia': {
      green: '#6c9a48', stems: [4, 4, 3], out: 0.24, lean: 0.12, thick: 0.0016, stemA: '#8f8a5c', stemB: '#a4bb74', wool: 60, stand: [0.95, 0.2],
      rays: [9, 6], ray: { len: 0.0232, wide: 0.36, peak: 0.5, tip: 0.72, teeth: 2, tooth: 0.05, rows: 6, cols: 4, folds: 0.15, blunt: 0.26, loose: 0.8 }, ray0: '#e8a200', ray1: '#f7c200', foot: '',
      disc: { rad: 0.0078, dome: 0.6, cups: [74, 0.2, 1.15], curls: 2, old: 0.35 }, disc0: '#f6b51a', disc1: '#cf8110', disc2: '#cdb28c', cup: '#86a45a', ball: '#8fab5e', spent: '#dc9a30',
      deep: 1.5, fur: [44, 0.0022], down: 2, nod: 0.55, stages: { flower: [0.3, 0.7, 0, 0] },
      leaves: { n: [0, 0], from: 0.5, to: 0.6, per: 1, len: 0.1, most: 0.03, wide: 0.4, teeth: 0, lean: 0.8 },
      hearts: { crowns: [8, 4], per: [3, 2], out: 0.42, stalk: 0.075, len: 0.062, pairs: [[0.05, 0.07, 0.05], [0.2, 0.062, 0.022], [0.62, 0.022, 0]],
                blade: { off: 0.4, long: 0.5, half: 0.41, egg: 0.5, point: 0.07, notch: 0.34, teeth: 12, bite: 0.03, cup: 0.35, fold: 0.16, droop: 0.34, vein: 0.62 } },
      basal: 0, seed: '#eae4d6', dry: '#857052', fuzzy: true },
    'agoseris glauca': {
      green: '#809777', stems: [9, 8, 5], out: 0.09, lean: 0.42, thick: 0.0016, slim: 0.05, stemA: '#8fa86c', stemB: '#97b070', stemC: '#94604a', wool: 40, stand: [0.9, 0.2],
      rings: [[17, 1, 1.5, -0.3], [16, 0.95, 1.2, -0.15], [14, 0.9, 0.86, 0.1], [12, 0.74, 0.64, 0.95], [10, 0.62, 0.38, 1.35]], gape: 0.8, styles: [18, 0.25, 1.3, 0.62],
      ray: { len: 0.0138, wide: 0.175, rows: 4, cols: 4, folds: 0.2, loose: 0.5 }, ray0: '#dfb200', ray1: '#f3da12', foot: '', style: '#e3ad20',
      disc: { rad: 0.0047, dome: 0.5 }, disc0: '#e8c552', disc1: '#b98b24', cup: '#8fa470', ball: '#b9c690', spent: '#c98f3e',
      deep: 2.4, scales: [3, 7, 0.12], nod: 0.55, stages: { flower: [0.35, 0.65, 0, 0], late: [0.05, 0.4, 0.15, 0.4], seed: [0, 0, 0.05, 0.95] },
      clock: { n: [36, 12], rad: 0.0225, bare: 0.36, wide: 0.75, gone: [0.25, 1] }, pip: '#8a6136',
      leaves: { n: [0, 0], from: 0.5, to: 0.6, per: 1, len: 0.3, most: 0.15, wide: 0.1, teeth: 0, peak: 0.55, foot: 0.4, tip: 0.8, stalk: 0, rows: 8, wave: 0.8 },
      tuft: { n: [4, 2], per: [18, 7], out: 0.1, len: 0.14, wide: 0.095, stalk: 0.08, el: [0.3, 0.85], droop: 0.75 },
      basal: 0, seed: '#f4f3ec', dry: '#8d7253', fuzzy: true },
    'hieracium umbellatum': {
      green: '#809b73', stems: [7, 6, 4], out: 0.36, lean: 0.15, thick: 0.0019, stemA: '#86604c', stemB: '#93a878',
      rings: [[17, 1, 1.45, -0.25], [13, 0.8, 1.26, -0.15], [12, 0.58, 1.02, -0.05], [9, 0.4, 0.72, 0]], gape: 0.35, styles: [16, 0.1, 0.85, 0.4], knot: 22, cut: 2, roll: 4.2,
      ray: { len: 0.0098, wide: 0.215, less: 0.17, rows: 3, cols: 2, folds: 0.12, loose: 0.6 }, ray0: '#eab400', ray1: '#f8dc16', foot: '', style: '#f0b41c',
      disc: { rad: 0.0033, dome: 0.5 }, disc0: '#e8c552', disc1: '#b98b24', cup: '#3f4b27', ball: '#7d8a55', spent: '#d08a3a',
      deep: 2.5, scales: [3, 6, 0.3], stages: { flower: [0.6, 0.35, 0.05, 0], full: [0.32, 0.35, 0.2, 0.13], late: [0.1, 0.25, 0.25, 0.4] },
      clock: { n: [32, 8], rad: 0.0108, bare: 0.36, wide: 0.8, gone: [0.4, 1] }, pip: '#4e3f3a',
      boughs: { n: [4, 2], from: 0.78, to: 0.95, lean: 0.62, reach: 0.95, leaves: [2, 1], twigs: [2, 0], shoot: 1 },
      leaves: { n: [28, 9], from: 0.03, to: 0.86, per: 1, len: 0.11, most: 0.09, wide: 0.19, teeth: 4, peak: 0.4, foot: 0.4, tip: 0.9, stalk: 0.03, lean: 1, droop: 0.55, taper: 0.45, rows: 6 },
      basal: 0, seed: '#cfc5b0', dry: '#84776a', fuzzy: false },
  };
  let T = KINDS['helianthus pauciflorus'];
  function colours() {
    if (!T.C) {
      T.C = { ray0: handRgb(T.ray0), ray1: handRgb(T.ray1), foot: T.foot ? handRgb(T.foot) : null,
              disc0: handRgb(T.disc0), disc1: handRgb(T.disc1), cup: handRgb(T.cup), ball: handRgb(T.ball),
              stemA: handRgb(T.stemA), stemB: handRgb(T.stemB), seed: handRgb(T.seed), star: T.star ? handRgb(T.star) : null, pale: T.pale ? handRgb(T.pale) : null, dry: handRgb(T.dry || '#5c4a3c'),
              spent: handRgb(T.spent || '#b08a3a'), disc2: T.disc2 ? handRgb(T.disc2) : null, stemC: T.stemC ? handRgb(T.stemC) : null, pip: T.pip ? handRgb(T.pip) : null, style: T.style ? handRgb(T.style) : null, hair: handRgb('#eeeee6') };
    }
    return T.C;
  }

  // Gumweed's cup: a ball of narrow scales in rows, each standing off it and
  // curled back at its tip. In bud they close over the top.
  function hooks(B, o, ax, R, bud, dry, rnd) {
    const C = colours(), Q = T.hooks, deep = R * T.deep, rows = Q.rows[bud ? 1 : 0], ball = R * 1.18;
    handLathe(B.pig, o, ax, bud ? [[0, R * 0.4], [deep * 0.5, ball * 0.95], [deep * 1.05, ball * 0.85], [deep * 1.5, 0]]
      : [[0, R * 0.4], [deep * 0.5, ball], [deep + R * 0.2, R]], B.n(8, 5),
              (k) => handLit(dry ? handMix(C.dry, C.stemB, 0.15) : handMix(C.cup, C.ball, 0.5 * k).map((v) => v * (0.72 + 0.2 * k)), 0.2));
    for (let r = 0; B.whole() && r < rows; r++) {
      // Low scales lie out and back, high ones stand up; each row between the last.
      const x = (r + 0.5) / rows, lean = bud ? 1.75 - 1.6 * x : 1.7 - 0.75 * x, n = bud && r === rows - 1 ? 5 : Q.per;
      for (let j = 0; j < n; j++) {
        const f = handRing(ax, (j + 0.5 * (r % 2) + 0.3 * rnd()) / n * 6.2832, lean + 0.15 * rnd()), up = deep * (bud ? 0.15 + 1.45 * x : 0.12 + 0.8 * x);
        const wide = bud ? ball * Math.sqrt(Math.max(0.05, 1 - Math.pow((x - 0.35) / 0.68, 2))) : ball * (0.86 + 0.1 * x);
        handSheet(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, up), _hdMul(f.r, wide * 0.9))), f.t, f.n, {
          len: R * Q.len * (0.8 + 0.4 * rnd()), wid: R * 0.33, rows: 2, cols: 1, profile: (y) => 1 - 0.6 * y,
          bend: (y) => 0.3 - 1.9 * y * y, col: (y) => handLit(dry ? handMix(C.dry, C.seed, 0.4) : handMix(C.cup, C.ball, 0.3 + 0.9 * y), 0.4) });
      }
    }
  }

  // Thin bracts in a ring under a head, `wide` from its middle.
  function bracts(B, o, ax, wide, hue, lean, curl, long, rnd) {
    const Q = T.thin, R = T.disc.rad, n = B.n(Q[0], 6);
    for (let j = 0; j < n; j++) {
      const f = handRing(ax, (j + 0.5 * rnd()) / n * 6.2832, lean + 0.3 * (rnd() - 0.5)), v = 0.8 + 0.35 * rnd();
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, wide)), f.t, f.n, { len: R * Q[1] * long * (0.8 + 0.4 * rnd()), wid: R * Q[2] * B.n(1, 1.7), rows: B.n(3, 1), cols: 1, profile: (x) => 1 - 0.92 * x * x,
                                                               bend: (x) => -curl * x * x, col: (x) => handLit(hue.map((c) => c * v * (0.85 + 0.25 * x)), 0.35) });
    }
  }

  // Hairs standing off a cup or a bud, `tall`, as wide as `rad(k)` says.
  function fur(B, o, ax, tall, rad) {
    const C = colours();
    for (let j = 0; B.whole() && j < T.fur[0]; j++) {
      const k = 0.06 + 0.9 * ((j + 0.5) / T.fur[0]), f = handRing(ax, j * 2.39996, 1.15);
      handSliver(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, tall * k), _hdMul(f.r, rad(k)))), f.t, _hdCross(f.t, f.n), T.fur[1] * (0.7 + 0.6 * ((j * 0.57) % 1)), 0.0005, 0, handLit(handMix(C.cup, C.hair, 0.3), 0.3), handLit(C.hair, 0.6));
    }
  }

  // A disc drawn floret by floret (`T.disc.cups`), as far in as `old` each a small open
  // cup, pale at its rim; those still shut are low points. In seed, chaff.
  const rise = (k) => (k > 0.9 ? (1 - k) * 4.5 : k > 0.5 ? 0.45 + (0.9 - k) : 0.85 + (0.5 - k) * 0.3);        // the dome's own height, `k` out from its middle
  function florets(B, top, ax, rr, dome, old, c1, c0) {
    const [n, tall, wide, cut] = T.disc.cups, r = rr * wide / Math.sqrt(n), one = [0, 0].map((_, i) => handLit(i ? c1 : c0, cut ? 0.7 : 0.3));
    for (let i = 0; i < n; i++) {
      const k = Math.pow((i + 0.5) / n, 0.44), a = i * 2.39996, d = handRing(ax, a, 1.25 * k).t, open = 1 - k < old, h = rr * tall * (0.8 + 0.4 * ((i * 0.7548777) % 1));
      const at = _hdAdd(top, _hdAdd(_hdMul(handRing(ax, a, 1.571).t, rr * 0.98 * k), _hdMul(ax, dome * rise(k))));
      for (let e = 0; e < (old < 0 ? 3 : open ? T.disc.curls || 0 : 0); e++) {
        // The styles, curled over it; or all that is left of it, two stiff points.
        const g = old < 0 ? handRing(d, i + e * 3, 0.1 + 0.25 * ((i * 0.7548777 + e * 0.4) % 1)) : handRing(d, i * 1.9 + e * 2.2, 1.15 + 0.5 * ((i * 0.569 + e * 0.37) % 1));
        handSliver(B.pig, _hdAdd(at, _hdMul(d, old < 0 ? 0 : h * 1.1)), g.t, old < 0 ? g.r : _hdCross(g.t, d), old < 0 ? rr * (0.26 + 0.12 * e) : r * 1.9, r * (old < 0 ? 0.95 : 0.36), 0, one[old < 0 ? 0 : 1], one[1]);
      }
      if (old < 0) continue;
      if (open) handStar(B.pig, at, d, a, 5, [r, h], cut ? [r * cut, h * 0.75] : null, one[0], one[1], 0.2);
      else handStar(B.pig, _hdAdd(at, _hdMul(d, h * 0.8)), d, a, 4, [r, -h], null, one[1], one[0]);
    }
  }

  // A head that is all rays, and what it comes to: a cup of scales with straps in rings;
  // the cup shut on them, withered; a ball of seeds, each under its own brush, over the
  // scales turned back; and those alone.
  function straps(B, o, ax, state, old, dry, rnd) {
    const C = colours(), whole = B.whole(), R = T.disc.rad * B.n(1, 1.15), Y = T.ray, Q = T.clock, tall = R * T.deep, open = state === 'open';
    if (state === 'seed') {
      const n = B.n(T.roll ? 15 : 13, 6), brown = handMix(C.dry, C.cup, dry ? 0 : 0.25), K = T.roll ? 0.7 : 1;
      handLathe(B.pig, o, ax, [[0, R * 0.45], [R * 0.35, R * 0.6 * K], [R * 0.7 * K, 0]], B.n(7, 4), () => handLit(handMix(C.dry, C.seed, 0.3), 0.15));
      for (let j = 0; j < n; j++) {
        const f = handRing(ax, (j + 0.4 * rnd()) / n * 6.2832, (T.roll ? 0.85 : 1.75) + 0.35 * rnd()), v = 0.75 + 0.45 * rnd() + (T.roll && j % 2 ? 0.25 : 0);
        handSheet(B.pig, _hdAdd(o, _hdMul(f.r, R * 0.45)), f.t, f.n, { len: tall * (0.75 + 0.3 * rnd()), wid: R * B.n(T.roll ? 0.36 : 0.62, 1), rows: B.n(T.roll ? 5 : 3, 1), cols: 1, profile: (x) => 1 - (T.roll ? 0.6 : 0.8) * x, bend: [0, -(T.roll || 1.1)],
                                                                        col: (x) => handLit(_hdMul(handMix(brown, C.stemB, dry ? 0 : 0.3 * (1 - x)), v), 0.3) });
      }
      if (rnd() < Q.gone[dry ? 1 : 0]) return;
      const c = _hdAdd(o, _hdMul(ax, R * 0.4)), m = B.n(Q.n[0], Q.n[1]);
      for (let j = 0; j < m; j++) {
        const z = 1 - 1.55 * (j + 0.5) / m, d = _hdUnit(_hdAdd(_hdMul(ax, z), _hdMul(handRing(ax, j * 2.39996, 1.571).t, Math.sqrt(1 - z * z)))), s = _hdPerp(d), l = Q.rad * (0.9 + 0.2 * rnd());
        const at = _hdAdd(c, _hdMul(d, l * Q.bare)), silk = l * (1 - Q.bare);
        if (whole) handSliver(B.pig, _hdAdd(c, _hdMul(d, R * 0.3)), d, s, l * Q.bare, 0.0011, 1, handLit(C.pip, 0.2), handLit(_hdMul(C.pip, 0.7), 0.2));
        for (let e = 0; e < B.n(2, 1); e++) {
          handSheet(B.fuzz, at, d, _hdTurn(s, d, j + e * 1.571), { len: silk, wid: silk * Q.wide * B.n(1, 1.5), rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => handLit(C.seed, 0.95) });
        }
        for (let e = 0; whole && e < 4; e++) {
          const h = handRing(d, j + e * 1.571 + rnd(), 0.15 + 0.5 * Q.wide * rnd());
          handSliver(B.pig, at, h.t, h.r, silk * (0.8 + 0.3 * rnd()), 0.0004, 0, handLit(C.seed, 0.8), handLit(C.seed, 0.95));
        }
      }
      return;
    }
    // The cup, and its scales in rows, each row between the last.
    const wide = open ? (k) => R * (k < 0.35 ? 0.5 + 1.35 * k : 0.97 + 0.1 * (k - 0.35)) : (k) => R * (k < 0.35 ? 0.5 + 1.5 * k : 1.02 - (state === 'bud' ? 0.95 : 0.6) * (k - 0.35));
    handLathe(B.pig, o, ax, [0, 0.35, 0.7, 1].map((k) => [tall * k, wide(k)]), B.n(8, 5), (k) => handLit(_hdMul(dry ? C.dry : handMix(C.cup, C.stemB, 0.2), (T.scales[2] > 0.2 ? 0.62 : 0.8) + 0.2 * k), 0.2));
    const S = T.scales;
    for (let r = 0; whole && r < S[0]; r++) {
      for (let j = 0; j < S[1]; j++) {
        const x = 0.04 + 0.6 * r / S[0], f = handRing(ax, (j + 0.5 * (r % 2) + 0.2 * rnd()) / S[1] * 6.2832, 0.18 + S[2] * (1 - r / S[0])), v = 0.8 + 0.35 * rnd();
        handSheet(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, tall * x), _hdMul(f.r, wide(x) * 1.02))), f.t, f.n, { len: tall * (0.42 + 0.12 * r), wid: R * 0.72, rows: 2, cols: 1, profile: handOutline(0.35, 0.8, 0.8, 1),
                                                                                                             bend: [0.1, (open ? 0.1 : 0.35) - 2 * S[2]], col: (y) => handLit(_hdMul(handMix(C.cup, C.ball, 0.9 * (1 - y)), v), 0.3) });
      }
    }
    const top = _hdAdd(o, _hdMul(ax, tall * 0.94));
    if (state === 'bud') {
      if (old > 0.6) handLathe(B.pig, top, ax, [[0, R * 0.38], [R * 0.5, R * 0.42], [R * (0.5 + old), 0]], B.n(6, 4), (k) => handLit(handMix(C.ray0, C.ray1, k), 0.4));
      return;
    }
    if (state === 'spent') {
      for (let j = 0; j < B.n(9, 3); j++) {
        const f = handRing(ax, j * 2.39996, 0.05 + 0.3 * rnd()), z = 3 * (rnd() - 0.5), c = handMix(C.spent, j % 3 ? C.ray0 : C.hair, 0.6 * rnd());
        handSheet(B.pig, _hdAdd(top, _hdMul(f.r, R * 0.32 * rnd())), f.t, f.n, { len: Y.len * (0.3 + 0.4 * rnd()), wid: Y.len * Y.wide * B.n(0.65, 1.6), rows: B.n(3, 1), cols: 1, profile: (x) => 1 - 0.4 * x, bend: [0.1, 0.8 - 2 * rnd()], twist: (x) => z * x, col: () => handLit(c, 0.5) });
      }
      return;
    }
    // The straps: square at the end, and toothed.
    const gape = T.gape + (1 - T.gape) * old;
    T.rings.forEach((q, r) => {
      const n = r < 2 || whole ? B.n(q[0], 8 - 2 * r) : 0;
      for (let k = 0; k < n; k++) {
        const f = handRing(ax, (k + 0.5 * (r % 2) + (rnd() - 0.5) * (Y.loose || 0.5)) / n * 6.2832 + r, (q[2] + 0.22 * (rnd() - 0.5)) * gape), len = Y.len * q[1] * (0.86 + 0.24 * rnd()), wid = Y.len * Y.wide * (1 - (Y.less || 0.07) * r) * B.n(1, 1.7), v = 0.93 + 0.1 * rnd();
        const e = handSheet(B.pig, _hdAdd(top, _hdMul(f.r, R * (0.8 - 0.16 * r))), f.t, f.n, {
          len: len, wid: wid, rows: B.n(Y.rows, 1), cols: B.n(Y.cols, 1), profile: (x) => 0.5 + 0.5 * Math.min(1, x * 1.7), cup: 0.5, bend: [0.05, q[3] + 0.35 * (rnd() - 0.5)], twist: (x) => (k % 3 - 1) * 0.35 * x,
          col: (x, u) => handLit(_hdMul(handMix(C.ray0, C.ray1, x), v * (1 - (Y.folds || 0) * (Y.cols > 3 ? 1 - Math.abs(2 * Math.abs(u) - 1) : 1 - Math.abs(u)) * (1 - 0.4 * x))), 0.7), back: (x) => handMix(C.ray0, C.ray1, 0.3 + 0.4 * x) });
        for (let j = -2; whole && r < (Y.cut || 3) && j < 3; j++) {
          handSliver(B.pig, _hdAdd(_hdSub(e.at, _hdMul(e.dir, 0.0002)), _hdMul(_hdCross(e.up, e.dir), j * wid * 0.19)), _hdTurn(e.dir, e.up, j * 0.05), _hdCross(e.up, e.dir), wid * (j % 2 ? 0.3 : 0.2), wid * 0.21, 0, handLit(C.ray1, 0.7), handLit(C.ray1, 0.7));
        }
      }
    });
    handLathe(B.pig, top, ax, [[0, R * 0.45], [R * 0.2, R * 0.27], [R * 0.28, 0]], B.n(7, 4), () => handLit(_hdMul(C.ray0, 0.9), 0.5));
    // The last to open: a knot of short points, deeper in colour, at every lean over the dome.
    for (let j = 0; whole && j < (T.knot || 0); j++) {
      const x = Math.sqrt((j + 0.5) / T.knot), f = handRing(ax, j * 2.39996, 0.1 + 0.95 * x), l = Y.len * (0.24 + 0.16 * rnd());
      handSliver(B.pig, _hdAdd(top, _hdMul(f.r, R * 0.3 * x)), f.t, _hdCross(f.t, f.n), l, Y.len * 0.11, 0, handLit(_hdMul(C.style, 0.8), 0.6), handLit(handMix(C.style, C.ray1, 0.35), 0.8));
    }
    // The styles, each with its two arms curled away.
    const st = T.styles;
    for (let j = 0; whole && j < st[0]; j++) {
      const f = handRing(ax, j * 2.39996 + 0.7, (st[1] + (st[2] - st[1]) * Math.sqrt((j + 0.5) / st[0])) * gape), l = Y.len * st[3] * (1 + 0.58 * rnd()), at = _hdAdd(top, _hdMul(f.t, l)), c = handLit(C.style, 0.95);
      handSliver(B.pig, _hdAdd(top, _hdMul(f.r, R * 0.3)), f.t, _hdCross(f.t, f.n), l * 1.1, 0.0007, 0, c, c);
      for (const z of [-1, 1]) { const d = _hdTurn(f.t, f.n, z * 1.1); handSliver(B.pig, at, d, _hdCross(d, f.n), l * 0.17, 0.0005, 0, c, c); }
    }
  }

  // A head at `o` facing `ax`. `state`: 'bud', 'open', 'spent' (the rays
  // shrivelled and hanging) or 'seed'. `old` 0 to 1: how much of the disc has
  // opened and darkened.
  function head(B, o, ax, state, old, dry, rnd) {
    if (T.rings) { straps(B, o, ax, state, old, dry, rnd); return; }
    const C = colours(), R = T.disc.rad * B.n(1, 1.15), whole = B.whole();
    if (T.star && state === 'seed' && rnd() < 0.5) {
      // Its seed blown: the cup's bracts spread flat, pale and shining, round what bore them.
      const at = _hdAdd(o, _hdMul(ax, R * 0.4)), n = B.n(15, 7);
      handLathe(B.pig, o, ax, [[0, R * 0.4], [R * 0.45, R * 0.75], [R * 0.75, 0]], B.n(6, 4), () => handLit(dry ? handMix(C.dry, C.star, 0.6) : C.star, 0.3));
      for (let j = 0; j < n; j++) {
        const f = handRing(ax, (j + 0.4 * rnd()) / n * 6.2832, 1.45 + 0.35 * rnd());
        handSheet(B.pig, _hdAdd(at, _hdMul(f.r, R * 0.4)), f.t, f.n, { len: R * (1.7 + 0.7 * rnd()), wid: R * B.n(0.42, 0.7), rows: 1, cols: 1, profile: (x) => 1 - 0.85 * x,
                                                                         col: (x) => handLit(handMix(C.star, C.dry, dry ? 0.35 : 0.25 * (1 - x)), 0.7) });
      }
      return;
    }
    if (T.hooks) hooks(B, o, ax, R, state === 'bud', dry, rnd);
    if (state === 'bud' && T.hooks) return;
    if (state === 'bud' && T.thin) {
      // A low dome of shut florets in a double ring of thin bracts, their ends curled out.
      handLathe(B.pig, o, ax, [[0, R * 0.45], [R * 0.45, R * 1.02], [R * 0.75, R * 0.75], [R * 0.95, 0]], B.n(9, 5), (k) => handLit(handMix(C.ball, C.disc1, 0.2 + 0.4 * k), 0.2));
      if (whole) florets(B, _hdAdd(o, _hdMul(ax, R * 0.42)), ax, R, R * 0.5, 0, C.ball, handMix(C.ball, C.disc1, 0.6));
      for (let r = 0; r < B.n(2, 1); r++) bracts(B, _hdAdd(o, _hdMul(ax, R * 0.25 * r)), ax, R * 0.98, C.ball, 0.75 - 0.4 * r, 1.6, 0.78, rnd);
      return;
    }
    if (state === 'bud') {
      // A ball of scales, the rays' colour showing at its tip.
      handLathe(B.pig, o, ax, handEgg(R * 1.9, R * 0.95, B.n(5, 3), 0.8, 0.7), B.n(8, 5),
                (k, an) => handLit(dry ? C.dry : handMix(C.ball, C.ray0, Math.max(0, k - 0.75) * 3)
                  .map((v) => v * (0.85 + 0.15 * Math.sin(an * 5 + k * 14))), 0.2));
      if (T.fur && !dry) fur(B, o, ax, R * 1.7, (k) => R * 0.93 * Math.sqrt(Math.sin(3.1416 * Math.min(0.97, 0.1 + 0.85 * k))));
      return;
    }
    // The cup: a row of bracts under the head, turned back on the blanketflower;
    // a tall narrow one of the golden aster's, its bracts pressed to it.
    const nb = T.hooks || T.thin ? 0 : B.n(12, 6), deep = T.deep || 0;
    if (T.thin) {
      handLathe(B.pig, o, ax, [[-R * 0.1, R * 0.3], [R * 0.2, R * 0.98]], B.n(8, 5), () => handLit(dry ? C.dry : C.cup, 0.2));
      bracts(B, o, ax, R * 0.8, dry || state === 'seed' ? C.dry : C.cup, T.thin[3], T.thin[4], 1, rnd);
    }
    if (deep && !T.hooks) {
      handLathe(B.pig, o, ax, [[0, R * 0.35], [R * deep * 0.5, R * 0.92], [R * (deep + 0.2), R]], B.n(8, 5),
                (k) => handLit(dry ? C.dry : _hdMul(handMix(C.cup, C.stemB, 0.3 * k), T.fur ? 0.68 : 1), 0.2));
    }
    if (T.fur && !dry) fur(B, o, ax, R * deep, (k) => R * (k < 0.5 ? 0.35 + 1.14 * k : 0.9 + 0.08 * k));
    for (let j = 0; j < nb; j++) {
      const f = handRing(ax, j / nb * 6.2832, T.back ? 2.0 : deep ? 0.22 : 1.25), at = deep ? _hdAdd(o, _hdAdd(_hdMul(ax, R * deep * (j % 2 ? 0.2 : 0.42)), _hdMul(f.r, R * 0.86))) : o;
      handSheet(B.pig, at, f.t, f.n, { len: R * (T.back ? 1.3 : deep ? 1.25 : 1.15), wid: R * (T.back || deep ? 0.3 : 0.6), rows: B.n(2, 1), cols: 1,
                                       profile: handOutline(0.4, 0.7, T.back || deep ? 1.3 : 0.7, 1), bend: [0, T.back ? -0.5 : deep ? -0.25 : 0.5],
                                       col: (x) => handLit(dry ? C.dry : handMix(C.cup, C.disc1, T.back || deep ? 0 : 0.35 * x), 0.3) });
    }
    const seed = state === 'seed', spent = state === 'spent', top = _hdAdd(o, _hdMul(ax, R * (0.15 + deep)));
    // The disc: a dome of florets, opening from the rim.
    const dome = seed && T.swell ? R * T.swell * 1.1 : R * T.disc.dome * (seed || spent ? 1.25 : 1), rr = R * (seed && T.swell ? T.swell : seed && T.down ? (T.disc.cups ? 0.62 : 0.85) : seed && T.fuzzy ? 1.15 : 1);
    handLathe(B.pig, top, ax, [[0, rr], [dome * 0.45, rr * 0.9], [dome * 0.85, rr * 0.5], [dome, 0]], B.n(10, 6), (k) => {
      if (dry) return handLit(T.down ? handMix(C.dry, C.seed, 0.5) : T.swell ? C.seed : C.dry, 0.15);
      if (seed) return handLit(T.disc.cups && T.down ? _hdMul(C.dry, 0.8) : C.seed, 0.2);
      if (T.disc.cups) return handLit(spent && C.disc2 ? _hdMul(C.disc2, 0.5) : _hdMul(C.disc1, 0.75), 0.1);         // the dark between them
      // Rim to middle: open florets, then those still shut.
      return handLit(handMix(C.disc0, C.disc1, Math.min(1, Math.max(0, (k - old * 0.8) * 3))), 0.2);
    });
    if (whole && T.disc.cups && !(seed && T.down)) {
      if (seed) florets(B, top, ax, rr, dome, 0, handMix(C.seed, C.dry, 0.45), _hdMul(C.seed, 0.7));
      else florets(B, top, ax, rr, dome, spent && C.disc2 ? -1 : old, spent && C.disc2 || C.disc0, spent && C.disc2 ? _hdMul(C.dry, 0.8) : C.disc1);
    } else if (whole) {
      const nf = seed && T.disc.cups ? T.disc.cups[0] : seed && T.down ? 32 : T.disc.florets || 40, tall = T.disc.tall || 1;
      for (let i = 0; i < nf; i++) {
        const k = Math.sqrt((i + 0.5) / nf), d = handRing(ax, i * 2.39996, (seed && T.down ? 2 : 1.45) * k).t;
        const at = _hdAdd(top, _hdAdd(_hdMul(handRing(ax, i * 2.39996, 1.571).t, rr * 0.92 * k), _hdMul(ax, dome * (1 - k * k) * 0.95)));
        if (seed && T.fuzzy) {
          const fl = T.down || 1;
          handSheet(B.fuzz, at, d, _hdPerp(d), { len: R * 0.55 * fl, wid: R * 0.5 * fl, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
                                                 col: () => handLit(dry ? (T.down ? handMix(C.dry, C.seed, 0.75) : C.dry) : C.seed, 0.9) });
          // An arnica's bristles are stiff enough to see one by one.
          for (let e = 0; T.disc.cups && e < 2; e++) {
            const h = handRing(d, i + e * 3 + rnd(), 0.12 + 0.2 * rnd());
            handSliver(B.pig, at, h.t, h.r, R * 0.55 * fl * (0.75 + 0.35 * rnd()), 0.0004, 0, handLit(handMix(C.seed, C.dry, 0.5), 0.3), handLit(dry ? handMix(C.dry, C.seed, 0.6) : C.seed, 0.6));
          }
        } else {
          const open = !seed && (1 - k) < old, hue = handLit(dry ? C.dry : seed ? C.seed : open ? C.disc0 : C.disc1, 0.25);
          if (T.boughs) handStar(B.pig, _hdAdd(at, _hdMul(d, R * (open ? 0.24 : 0.17) * tall)), d, i, 3, [R * 0.09 * tall, -R * 0.24 * tall], null, hue, hue);
          else handLathe(B.pig, at, d, [[0, R * 0.07 * tall], [R * 0.12 * tall, R * 0.075 * tall], [R * (open ? 0.24 : 0.17) * tall, 0]], 3, () => hue);
        }
      }
    }
    if (seed) return;
    // The rays.
    const n = B.n(T.rays[0] + Math.floor(rnd() * T.rays[1]), 9), Y = T.ray;
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, (k + (rnd() - 0.5) * (Y.loose || 0.4)) / n * 6.2832, spent ? (C.disc2 ? 1.5 + 1.1 * rnd() : 2.2) : 1.42 + 0.14 * rnd());
      const len = Y.len * (0.9 + 0.2 * rnd()) * (spent ? (C.disc2 ? 0.95 : 0.7) : 1), tw = (rnd() - 0.5) * (spent && C.disc2 ? 4.5 : 0.5);
      const e = handSheet(B.pig, _hdAdd(top, _hdMul(f.r, rr * 0.85)), f.t, f.n, {
        len: len, wid: len * Y.wide * B.n(1, 1.3) * (spent ? (C.disc2 ? 0.85 : 0.6) : 1), rows: B.n(Y.rows || 5, 2), cols: B.n(Y.cols || (Y.rows ? 1 : 2), 1),
        // A wedge that ends square, for its teeth; else an oval drawn to its point.
        profile: Y.teeth && !Y.blunt && !spent ? (x) => 0.3 + 0.7 * Math.pow(x, 0.8) : Y.blunt && !spent ? (x) => Math.max(x > Y.peak ? Y.blunt : 0, handOutline(Y.peak, 0.32, Y.tip, 1)(x)) : handOutline(Y.peak, 0.32, Y.tip, 1),
        bend: spent ? (C.disc2 ? [-0.6, -1.6 * rnd()] : [0, -1.2]) : [0.12, -0.3 - 0.25 * rnd()],
        cup: spent ? 1.2 : -0.25, twist: (x) => tw * x,
        col: (x, u) => {
          let c = spent ? handMix(C.ray0, C.spent, 0.7) : handMix(C.ray0, C.ray1, x);
          if (C.foot && !spent) c = handMix(C.foot, c, Math.min(1, x / 0.16));
          const v = Y.folds ? 1 - Y.folds * (1 - Math.abs(2 * Math.abs(u) - 1)) * (1 - 0.5 * x)    // or creased twice
            : 1 - 0.07 * (0.5 + 0.5 * Math.cos(u * 11)) * (1 - 0.4 * x);       // lined along its length
          return [c[0] * v, c[1] * v, c[2] * v, 0.7];
        },
        back: (x) => (spent ? C.spent : handMix(C.ray0, C.ray1, 0.4 + 0.5 * x)) });
      if (whole && Y.teeth && !spent) {
        // Three teeth at its end.
        for (let j = -1; j <= 1; j++) {
          const w = len * Y.wide * (Y.blunt || 1);
          handSheet(B.pig, _hdAdd(Y.tooth ? _hdSub(e.at, _hdMul(e.dir, len * 0.03)) : e.at, _hdMul(_hdCross(e.up, e.dir), j * w * 0.33)), _hdTurn(e.dir, e.up, j * 0.12), e.up, {
            len: len * (Y.tooth || 0.14) * (Y.tooth && !j ? 0.8 : 1), wid: w * 0.34, rows: Y.tooth ? 2 : 1, cols: 1, profile: Y.tooth ? (x) => 1.04 - 0.75 * x * x : (x) => 1 - 0.9 * x,
            col: () => handLit(C.ray1, 0.7) });
        }
      }
    }
  }

  // Hairs all round a stem: locks that lie up it, or, by `T.stand`, short ones that stand off.
  function wool(B, pts, n, spin, rad) {
    const C = colours(), Q = T.stand || [0.03, 1];
    for (let j = 0; B.whole() && j < n; j++) {
      const k = (j + (j * 0.618034) % 1) / n, q = handAlong(pts, k), f = handRing(q.dir, j * 2.39996 + spin, Q[0] + 0.12 * ((j * 0.755) % 1)), r = rad(k);
      handSliver(B.pig, _hdAdd(q.at, _hdMul(f.r, r * 0.9)), f.t, _hdCross(f.t, f.n), (T.stand ? T.thick : r) * Q[1] * (4 + 5 * ((j * 0.57) % 1)), r * (T.stand ? 0.3 : 0.7), 0,
                 handLit(handMix(C.stemB, C.hair, 0.2), 0.3), handLit(T.stand ? handMix(C.stemB, C.hair, 0.6) : C.hair, 0.6));
    }
  }

  // A heart-shaped blade `L` long, from `at` (where its stalk ends) heading `dir`, its face to `up`: a fan round that point.
  function heart(B, at, dir, up, L, shade, rnd) {
    const E = T.hearts.blade, part = B.leaf, side = _hdUnit(_hdCross(up, dir)), whole = B.whole(), n = whole ? 4 * E.teeth : 8, rings = whole ? [0.5, 1] : [1], base = part.pos.length / 3;
    const A = E.long * E.long, W = E.half * E.half, q = E.off * E.off / A - 1, cup = E.cup * (0.5 + rnd()), droop = E.droop * (0.5 + rnd()), wave = 6.28 * rnd();
    const put = (k, share) => {
      const th = -3.1416 + 6.2832 * k / n, c = Math.cos(th), s = Math.sin(th), a2 = c * c / A + s * s / W, b2 = -2 * c * E.off / A, back = 3.1416 - Math.abs(th);
      const r = ((-b2 + Math.sqrt(b2 * b2 - 4 * a2 * q)) / (2 * a2) + (c > 0 ? E.point * Math.pow(c, 14) : 0)) * (1 - Math.exp(-back * back / (E.notch * E.notch))) * share
              * (whole && share === 1 ? 1 + E.bite * (k % 2 ? 1 : -1) * Math.min(1, back * 2.5) : 1);
      const a = r * c, b = r * s * (1 + E.egg * (0.4 - a)), v = shade * (0.88 + 0.12 * Math.max(0, a) + (whole && share < 1 ? 0.05 * (k % 2) : 0));
      const p = _hdAdd(at, _hdAdd(_hdMul(dir, a * L), _hdAdd(_hdMul(side, b * L), _hdMul(up, L * (cup * b * b + E.fold * Math.abs(b) - droop * Math.max(0, a) * Math.max(0, a) + 0.018 * share * Math.sin(3 * th + wave))))));
      p[1] = Math.max(0.002, p[1]);
      _hdVert(part, p, [v * 0.97, v, v * 0.9], Math.max(-1, Math.min(1, b / (E.half * 1.15))), E.vein * Math.max(0, Math.min(1, (a + 0.14) / 1.02)));
    };
    put(n / 2, 0);
    for (const share of rings) for (let k = 0; k <= n; k++) put(k, share);
    for (let k = 0; k < n; k++) {
      const i0 = base + 1 + k;
      part.idx.push(base, i0, i0 + 1);
      if (rings.length > 1) part.idx.push(i0, i0 + n + 1, i0 + 1, i0 + 1, i0 + n + 1, i0 + n + 2);
    }
  }
  // One on its stalk: heading `az` round the plant, the stalk `el` above level and `len` long, the blade held at `be`.
  function stalked(B, at, az, el, len, be, L, rnd) {
    const e = len > 0.004 ? handSheet(B.leaf, at, handDir(az, el), handDir(az, el + 1.571), { len: len, wid: 0.0017 * B.n(1, 1.6), rows: B.n(3, 1), cols: 1, profile: () => 1, bend: [0, -0.35], uv: 'par', col: () => [0.86, 0.88, 0.7] }) : { at: at };
    heart(B, e.at, handDir(az, be), handDir(az, be + 1.571), L, 0.84 + 0.26 * rnd(), rnd);
  }
  function crowns(B, o, rnd) {
    const Q = T.hearts, n = B.n(Q.crowns[0], Q.crowns[1]), size = Math.min(1, o.H / 0.4);
    for (let c = 0; c < n; c++) {
      const az = c * 2.39996 + 0.7 * rnd(), far = o.W * Q.out * Math.sqrt((c + 0.3) / n), per = B.n(Q.per[0], Q.per[1]), spin = rnd() * 6.2832;
      for (let i = 0; i < per; i++) {
        const a = spin + (i + 0.4 * rnd()) * 6.2832 / per, k = size * (0.65 + 0.5 * rnd());
        stalked(B, [Math.cos(az) * far, 0.002, Math.sin(az) * far], a, 0.7 + 0.5 * rnd(), Q.stalk * k, 0.3 - 0.45 * rnd(), Q.len * k * B.n(1, 1.1), rnd);
      }
    }
  }

  // Leaves two to a joint, straight across from each other, each pair a quarter turn on.
  function pairs(B, pts, Q, leaf, rnd) {
    const spin = rnd() * 6.2832, n = B.n(Q[0], Math.ceil(Q[0] * 0.4));
    for (let j = 0; j < n; j++) {
      const k = Q[1] + (Q[2] - Q[1]) * j / Math.max(1, n - 1), q = handAlong(pts, k), a = spin + j * 1.5708 + 0.16 * (rnd() - 0.5);
      for (const z of [0, 3.1416]) { const f = handRing(q.dir, a + z, (T.leaves.lean || 0.85) + 0.16 * (rnd() - 0.5)); handLeaf(B, q.at, f.t, T.leaves.roll ? _hdTurn(f.n, f.t, T.leaves.roll * (2 * rnd() - 1)) : f.n, leaf(k)); }
    }
  }

  // The share of heads in each state, by stage: [bud, open, spent, seed].
  const STAGES = {
    leaf: null,
    budded: [1, 0, 0, 0],
    flower: [0.4, 0.6, 0, 0],
    full: [0.15, 0.65, 0.2, 0],
    late: [0, 0.4, 0.25, 0.35],
    seed: [0, 0, 0.1, 0.9],
    dry: [0, 0, 0, 1],
  };
  const STATES = ['bud', 'open', 'spent', 'seed'];

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const mix = (T.stages && T.stages[st]) || STAGES[st], dry = st === 'dry', L = T.leaves;
    let h = 0;
    const next = () => {                           // the state of the head that comes next
      const u = (h * 0.618034 + 0.3) % 1;
      let acc = 0;
      for (let s = 0; s < 4; s++) { acc += mix[s]; if (u < acc) return STATES[s]; }
      return 'seed';
    };
    const put = (at, dir) => {
      if (!mix) return;
      const state = next();
      h++;
      const o0 = T.disc.old || 0.25;
      head(B, at, dir, state, o0 + (1 - o0) * rnd(), dry, rnd);
    };
    const leaf = (len, k) => ({ len: len, wid: len * L.wide * B.n(1, 1.3), stalk: len * (L.stalk == null ? 0.08 : L.stalk), peak: L.peak || 0.36,
                                foot: L.foot || 0.3, tip: L.tip || 1.3, teeth: L.most && len < 0.027 ? 0 : L.teeth, rise: 0.2, droop: (L.droop || 0.2) + 0.3 * rnd(), fold: 0.35,
                                shade: (0.8 + 0.25 * rnd()) * (0.8 + 0.2 * k), rows: L.rows || (L.most ? 4 : 6), cols: 2, veins: L.veins, wave: L.wave ? { amp: L.wave, k: 1.5 + rnd(), ph: 6.28 * rnd() } : null, twist: L.wave ? 1.8 * (rnd() - 0.5) : 0 });
    // The leaves at the ground, where a kind keeps a clump of them.
    for (let i = 0; i < (dry ? 0 : B.n(T.basal, Math.ceil(T.basal * 0.6))); i++) {
      const az = i * 2.39996 + 0.5, el = 0.5 + 0.5 * rnd(), len = Math.min(0.13, H * 0.2) * (0.7 + 0.5 * rnd());
      handLeaf(B, [Math.cos(az) * 0.012, 0.004, Math.sin(az) * 0.012], handDir(az, el), handDir(az, el + 1.571),
               Object.assign(leaf(len, 1), { stalk: len * 0.3, droop: 0.6 + 0.3 * rnd(), teeth: i % 2 ? L.teeth : 0 }));
    }
    // Or crowns of them, some with a stem and some without.
    for (let c = 0, Q = T.tuft, n = Q && !dry ? B.n(Q.n[0], Q.n[1]) : 0; c < n; c++) {
      const az = c * 2.39996 + 0.6 * rnd(), far = W * Q.out * Math.sqrt((c + 0.3) / n), per = B.n(Q.per[0], Q.per[1]), spin = rnd() * 6.2832;
      for (let i = 0; i < per; i++) {
        const a = spin + i * 2.39996, el = Q.el[0] + Q.el[1] * rnd(), len = Math.min(Q.len, H * Q.len * 2.4) * (0.6 + 0.5 * rnd());
        handLeaf(B, [Math.cos(az) * far + Math.cos(a) * 0.005, 0.004, Math.sin(az) * far + Math.sin(a) * 0.005], handDir(a, el), handDir(a, el + 1.571),
                 Object.assign(leaf(len, 1), { wid: len * Q.wide * B.n(1, 1.3), stalk: len * Q.stalk, droop: Q.droop + 0.4 * rnd(), rows: L.wave ? 8 : 6 }));
      }
    }
    if (T.hearts && !dry) crowns(B, o, rnd);
    const stems = B.n(o.v ? T.stems[1] : T.stems[0], T.stems[2]);
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + rnd() * 0.5, out = Math.sqrt((i + 0.5) / stems);
      const c0 = [Math.cos(az) * W * T.out * out, 0, Math.sin(az) * W * T.out * out];
      const d0 = handDir(az, 1.571 - 0.04 - T.lean * out);
      const len = H * (T.low ? (0.8 + 0.15 * rnd()) * (1.02 - T.low * out * out) : T.fuzzy ? 0.72 + 0.26 * rnd() : 0.82 + 0.17 * rnd());
      const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.75)), len, B.n(8, 4), 1);
      const rad = (k) => T.thick * (1 - (T.slim == null ? 0.5 : T.slim) * k), aged = C.stemC && mix && next() === 'seed';
      handTube(B.pig, pts, rad, B.n(5, 3), (k) => {
        const c = dry ? C.dry : aged ? handMix(C.stemC, C.stemB, 0.2 * k) : handMix(C.pale && i % 5 % 2 ? C.pale : C.stemA, C.stemB, Math.min(1, k * 1.3)), v = 0.66 + 0.34 * Math.min(1, k * 4);
        return [c[0] * v, c[1] * v, c[2] * v, 0.1];
      });
      if (T.wool && !dry) wool(B, pts, T.wool, i, rad);
      if (B.whole() && !dry && T.fuzzy && !T.wool) {
        handHairs(B.pig, pts, rad, { per: 700, len: 0.0015, wid: 0.00036, lean: 1.1, spin: 6.283 * rnd(), c0: handLit(handMix(C.stemB, C.hair, 0.25), 0.3), c1: handLit(handMix(C.stemB, C.hair, 0.7), 0.5) });
      }
      if (!dry) {
        const one = (k) => leaf(Math.min(L.most || 0.15, H * L.len) * (1 - (L.taper || 0.4) * k) * (0.9 + 0.2 * rnd()), k);
        handLeaves(B, pts, { n: B.n(L.n[0], L.n[1]), from: L.from, to: L.to, per: L.per, lean: L.lean || 0.75, leaf: one,
                             draw: L.roll ? (B, at, t, n, k) => handLeaf(B, at, t, _hdTurn(n, t, L.roll * (2 * rnd() - 1)), one(k)) : null }, rnd);
      }
      for (let j = 0; B.whole() && mix && j < (L.dead || 0) * (dry ? 2 : 1); j++) {
        const q = handAlong(pts, 0.05 + (dry ? 0.75 : 0.2) * rnd()), f = handRing(q.dir, rnd() * 6.2832, 1.3 + 0.5 * rnd()), v = 0.8 + 0.4 * rnd(), h = Math.min(q.at[1] * 0.95, H * L.len * (0.5 + 0.35 * rnd())), z = rnd() < 0.5 ? 1 : -1;
        handSheet(B.pig, q.at, f.t, f.n, { len: h, wid: h * L.wide * 1.5, rows: 4, cols: 2, profile: handOutline(0.4, 0.3, 1, 1), bend: [-0.4, -1.5], cup: 1.4, twist: (x) => 1.5 * x * z, col: () => handLit(_hdMul(C.dry, v), 0.3) });
      }
      if (!dry && L.pairs) pairs(B, pts, L.pairs, (k) => leaf(Math.min(L.most || 0.15, H * L.len) * (1 - (L.fall || 0) * k) * (0.9 + 0.2 * rnd()), k), rnd);
      if (T.hearts && !dry) {
        const spin = rnd() * 6.2832;
        T.hearts.pairs.forEach((g, j) => { for (const z of [0, 3.1416]) stalked(B, handAlong(pts, g[0] * (0.9 + 0.2 * rnd())).at, spin + j * 1.5708 + z + 0.3 * (rnd() - 0.5), 0.85, g[2] * Math.min(1, H / 0.4), 0.3 - 0.4 * rnd(), g[1] * Math.min(1, H / 0.4) * (0.85 + 0.3 * rnd()), rnd); });
      }
      const top = handAlong(pts, 1);
      put(top.at, _hdUnit(_hdLerp(top.dir, handDir(az, 0.6), T.nod || 0.25)));
      // The bushy ones: leafy branches from the stem's upper part, each rising
      // near to its level with a head at its end. In leaf they are short shoots.
      for (let b = 0; T.boughs && b < B.n(T.boughs.n[0], T.boughs.n[1]); b++) {
        const Q = T.boughs, k = Q.from + (Q.to - Q.from) * (b + rnd() * 0.5) / B.n(Q.n[0], Q.n[1]), q = handAlong(pts, k);
        const f = handRing(q.dir, b * 2.39996 + i * 1.3, Q.lean + 0.25 * rnd()), bl = len * ((1 - k) * (Q.reach || 1) * (0.75 + 0.3 * rnd()) + 0.05) * (mix || dry ? 1 : 0.6);
        const sp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.55)), bl, B.n(4, 2), 1);
        handTube(B.pig, sp, (x) => T.thick * (0.5 - 0.15 * x), B.n(4, 3), handLit(dry ? C.dry : handMix(C.stemA, C.stemB, T.rings ? 0.9 : 0.6), 0.1));
        if (T.wool && !dry) wool(B, sp, Math.round(T.wool * 0.2), b, (x) => T.thick * (0.5 - 0.15 * x));
        if (!dry) {
          handLeaves(B, sp, { n: B.n(Q.leaves[0], Q.leaves[1]), from: 0.1, to: 0.94, lean: 0.75,
                              leaf: (x) => leaf(Math.min(L.most, H * L.len) * (0.62 - 0.25 * x) * (0.85 + 0.3 * rnd()), 1) }, rnd);
        }
        const e = handAlong(sp, 1);
        put(e.at, T.nod ? _hdUnit(_hdLerp(e.dir, handDir(Math.atan2(e.dir[2], e.dir[0]), 0.5), T.nod)) : _hdUnit(_hdLerp(e.dir, [0, 1, 0], 0.2)));
        // Its own twigs, a few leaves and a head to each.
        for (let t = 0; (mix || dry) && Q.twigs && t < B.n(Q.twigs[0], Q.twigs[1]); t++) {
          const q2 = handAlong(sp, 0.42 + 0.3 * t + 0.12 * rnd()), f2 = handRing(q2.dir, t * 2.6 + b, 0.6 + 0.2 * rnd());
          const tp = handPath(q2.at, f2.t, _hdUnit(_hdLerp(f2.t, [0, 1, 0], 0.5)), Math.max(0.03, bl * (0.38 - 0.14 * t) * (0.8 + 0.4 * rnd())), 3, 1);
          handTube(B.pig, tp, T.thick * 0.33, 3, handLit(dry ? C.dry : handMix(C.stemA, C.stemB, 0.7), 0.1));
          if (!dry) handLeaves(B, tp, { n: Q.shoot, from: 0.1, to: 0.92, lean: 0.75, leaf: () => leaf(Math.min(L.most, H * L.len) * 0.4 * (0.8 + 0.4 * rnd()), 1) }, rnd);
          const e2 = handAlong(tp, 1);
          put(e2.at, _hdUnit(_hdLerp(e2.dir, [0, 1, 0], 0.2)));
        }
      }
      // The sunflower: one stem in three carries a second head, from its top pair of leaves.
      if (!T.fuzzy && !T.boughs && mix && i % 3 === 1) {
        const q = handAlong(pts, L.to), f = handRing(q.dir, i, 0.4);
        const sp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.7)), len * (1 - L.to) * 0.7, B.n(4, 2), 1);
        handTube(B.pig, sp, T.thick * 0.5, B.n(4, 3), handLit(dry ? C.dry : C.stemA, 0.1));
        const e = handAlong(sp, 1);
        put(e.at, e.dir);
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 7, p.bloom_end || 9);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.3) return 'flower';
    if (ph < 0.8) return 'full';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      rises: { leaf: true, budded: true },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

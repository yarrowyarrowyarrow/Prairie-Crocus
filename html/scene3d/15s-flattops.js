// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Four flat tops and a plume, made by hand (V4.50, V4.51; F369) ───────────
//
// Boreal yarrow, stiff goldenrod, Joe-Pye weed and pink pussytoes: four of
// the plants the owner starred, and four whose flowers are one thing, many
// small heads crowded at the ends of branches that all reach one level. The
// owner's notes, 21 December 2026, are about that crowd:
//
//   * yarrow: *"The flower head could be more dense."*
//   * stiff goldenrod: *"Flower structure is very different from actual. The
//     flowers ought to be more dense and the pistils ought to be coming out
//     of the flowers too."*
//   * Joe-Pye weed: *"This one looks mostly right. The flowers come from an
//     individual stalk though some stalks are lumped together for the whole
//     plant structure. Flower could be slightly more dense. The leaves come
//     off the stem of the stalk individually. (the pisque island county photo
//     may be the best representative)"*
//   * pink pussytoes: *"The leaves part of the plant does lay low but not
//     entirely flat against the gorund. The stems also have some thin leaves
//     rather than being bare. The leave are green but also silvery."*
//
// One model with four sets of numbers (KINDS), built on 15j-byhand.js's pen
// from the photographs the owner picked (iNaturalist photo ids):
//
//   * **yarrow** (742029447, 143722126, 214441910; leaves 586855591,
//     594533140): a white lace cap of small heads touching one another, each
//     five round rays about a cream middle; leaves cut twice into a feather,
//     grey-green, up a woolly stem and longer at the ground;
//   * **stiff goldenrod** (220516823, 417645951, 710934; 441445007): a domed
//     gold top of heads, each a few short rays about a bristle of florets and
//     styles; stiff grey oval leaves climbing a stout stem, large stalked
//     ones at the ground; a tan brush in seed (430833961, 13478372);
//   * **Joe-Pye weed** (250898204, the one the owner names; 424593258,
//     310074313): one dark stem a stalk, each with whorls of four toothed
//     lance leaves, and a wide domed top of dusty pink heads, each a narrow
//     cup of bracts with threads standing out of it;
//   * **pink pussytoes** (410492566, 77936898, 285828363; 83025575): a
//     silver mat of small spoon leaves held just off the ground; woolly stems
//     a hand high carrying a few narrow leaves and a knot of heads, each an
//     egg of papery bracts, rose below and white at the tip, a tuft showing.
//
// **The elegant goldenrod** (*Solidago lepida*, V4.51) is the stiff one's head
// carried another way. The owner: *"The flower layout needs work."* From its
// picks (47120870, 148982091, 471946224; in seed 561106820): not a flat top
// but a plume, the stem's last hand-span set all round with branches, long
// below and short above, each arching out and lined with small gold heads
// along its upper side; and lance leaves, toothed, crowded up the whole stem.
//
// **The prairie goldenrod** (V4.52), *Solidago missouriensis*, in 40% of the
// plans, is another plume. The owner: *"Leaves ought to be thinner and more
// sparse as the climb the stem."* From its picks (85686988, 354898222,
// 299038323, 231248976; the leaves 690074443, 78054071): a shorter, narrower
// plume than the elegant one's, its branches lined with heads along their
// upper side, on a smooth stem; and the leaves long, narrow and three-nerved,
// most of them in a tuft at the ground and on the stem's lowest third, few
// and small above.
//
// **The littleleaf and the field pussytoes** (*Antennaria microphylla*, *A.
// neglecta*, V4.58) are the pink one's kin: its knot of heads on a woolly
// stem over a mat, with their own numbers and, for the field one, its own
// leaves and a second head.
//
// Of the littleleaf pussytoes the owner wrote: *"plants are fluffy and cute,
// maybe more dense"*. From its picks (464420436, 400324; 291917054; the mat
// 137518144, 616512576; in seed 43654599): a knot of about a dozen heads
// pressed together, each an egg of papery bracts, straw-green below and white
// at the tip, with a soft white tuft; on a dozen white-woolly stems a hand
// high, small narrow leaves up each; over a close silver mat of rosettes of
// spoon leaves a centimetre long. Denser, as asked, in the mat, the stems and
// the knot.
//
// Of the field pussytoes: *"There is nothing good about this model. Start
// from scratch on it."* From its picks:
//
//   * **the leaves** (22555809, 9721470, 126506650): rosettes of spoons a
//     thumb long, with one nerve; green above and white with wool beneath,
//     so the wool shows as a white edge all round the leaf (a second sheet
//     under the first, a little larger); the youngest standing, the rest
//     held low;
//   * **the runners** (126506650): each rosette at the end of a slim runner
//     from an older one;
//   * **the heads**: the plant has two sexes, and they are the model's two
//     variants, so a planting holds both. The male (38403999, 34475133,
//     126506650, on which all three of the owner's colour clicks are): a knot
//     of white buttons, a dozen dark red-brown anthers standing out of each
//     like pins, yellow at their tips. The female (281908879): taller white
//     brushes; in seed (188632234, 285370606, 489063934) loose tan-pink fluff;
//   * **the stems** (1860880): purplish under their wool, a hand high, a few
//     narrow leaves pressed to them.
//
// **The late goldenrod** (*Solidago gigantea*, V4.74), in 56% of the plans, is
// a third plume, the largest. The owner has not reviewed it. From its
// photographs (406357169, 264551707, 9567301; the leaves 382324258, 51594321;
// in seed 430799380, 54541946): a pyramid on a tall smooth stem, brown to
// plum, its branches held well out and set with heads along their upper side;
// the tips of the low ones still in lime-green bud while the rest is gold
// (`tips`); small leaves among the lowest branches (`among`); the stem's
// leaves long, thin and toothed in their outer half, all the way up it.
//
// **The flat-topped goldenrod** (*Euthamia graminifolia*, V4.74), in 41%, is a
// flat top made of many. From its photographs (10148349, 674748, 427680918,
// 230239889; one head 325001111; the leaves 570845087): each stem forks in its
// upper part into leafy branches, all rising to one level, and each ends in
// its own small dome of heads (`sides`); a head is a narrow sticky cup, more
// cup than flower; the leaves like blades of grass, crowded to the top.
//
// **The tall showy yarrow** (*Achillea alpina*, V4.80) is the yarrow with heads large
// enough to count and leaves that are combs, not feathers. The owner has not
// reviewed it. From its photographs:
//
//   * **a head** (166377089, 93565998; from the side 166377083): eight millimetres
//     across. A dome of little open cups, cream with a gold anther here and there,
//     tan when they are done; six to eight white rays, each as broad as it is long
//     and two-lobed, held level under the dome with air between them;
//   * **a top** (166377083, 694337230): not one plate but a middle bunch and five
//     about it, each on its own branch, all at one level; the last one still in bud;
//   * **a leaf** (210805493; young, 198777982): a strap six to eight centimetres long
//     with some twenty sharp teeth a side pointing forward, all up the stem (153650482);
//   * **after** (194049595): each head a stiff rosette of papery bracts, rust-brown.
//
// **The small-leaved everlasting** (*Antennaria parvifolia*, V4.80) is the pussytoes
// in silver, and its heads are drawn large. The owner has not reviewed it. From
// its photographs:
//
//   * **the rosettes** (593567524, 232968850; one near, 557362343): four or five
//     centimetres across, ten spoons each, the youngest standing in the middle;
//     touching here and there and not a closed mat, on short runners (499884914).
//     A leaf has wool on both faces: no vein is seen on it, and its edge is white;
//   * **a knot** (286370197; from the side, 77177758): seven heads, one in the
//     middle and the rest leaning out of it. A head is a fat blunt barrel of white
//     wool with a little pink in it, short hairs standing off, out of papery
//     scales olive at the foot and white at their ends;
//   * **going over** (77177758): tan-pink, on yellow-green stems.
//
// **The showy pussytoes** (*Antennaria pulcherrima*, V4.80) is the tall one: no mat,
// but tufts of long silver lances, and it is male or female. The owner has not
// reviewed it. From its photographs:
//
//   * **a male's head** (553511792): a ball a centimetre across, packed with small
//     cups, each with a dark pit, brown pins with pale ends standing out of them;
//     eight to ten in a knot, the middle one first and now and then brown. **Gone by**
//     (221828610, 145307624): a goblet of tan scales, white and blunt at its brim,
//     and in it a dome of white bristles;
//   * **a female's** (411260762): a blunt cushion of cream silk in brown papery
//     scales, a dozen close together. **In seed** (417857307): long white brushes
//     with brown threads, and the knot has fallen open;
//   * **its leaves** (409613919): lances of eight to thirteen centimetres, about seven
//     times as long as wide, felted silver-green over and white beneath, standing and
//     arching over; their three nerves are too faint in the felt to draw. Up the stem
//     (145307610) they lie close to it and shorten, and it is white with wool.
//
// **Two for the wild walks** (V5.15, F501). The sticky goldenrod (*Solidago glutinosa*):
// a low wand, bunches of three and four large heads close to the stem over its upper
// half, the top ones open first (540554632, 242096528, 242594625); spoon leaves at the
// foot, few and narrow above; in seed tan stars (322765469). The tall goldenrod (*S.
// altissima*): the late one's plume, broader and in tiers, on a grey-green stem as tall
// as a person (726676851, 707863752); leaves narrow, hardly toothed, close all round and
// bent down at their ends (228310937, 207089854); in snow a tan plume, the dead leaves
// still hanging in curls (462242649: `holds`). Their stems and heads are counted by eye.
//
// **Through the year**, each from the months recorded for it: leafy stems (a
// mat, for the pussytoes); buds; flower; the last heads among the first gone
// to seed; seed; and the dry stems holding their tops through the winter.
//
// Estimates, stated (P9): each kind's stems (KINDS: the catalogue's count for
// the yarrow, the goldenrod and Joe-Pye weed, fewer for the pussytoes), the
// heads drawn in a top (about a hundred, of several hundred on a yarrow), and
// every colour here, read off the photographs by eye and by the owner's clicks. For
// the tall showy yarrow: its stems (the catalogue's five: no photograph shows a
// clump), its leafy shoots (five, for the one seen beside the stem in 694337230), and
// sixty heads to a top where the photographs show fifty to a hundred. For the
// small-leaved everlasting: its rosettes (thirty-eight) and stems (nine; the catalogue
// has eight). For the showy pussytoes: its tufts (sixteen, six leaves each) and that a
// female has one stem fewer; the catalogue has four stems. Of these three's triangles,
// a showy pussytoes' go nine tenths to its heads, a showy yarrow's six tenths to its
// heads and a third to its combs, an everlasting's two thirds to its rosettes. For the two
// pussytoes of V4.58: a littleleaf's mat (a hundred rosettes), stems (twelve; the
// catalogue has eight) and heads to a knot (twelve); a field pussytoes' rosettes
// (twenty-four), stems (nine) and heads to a knot (six to eight); a male head's
// pins (twelve); that a plant is as likely male as female. For the two
// goldenrods of V4.74: the flat-topped one's stems (nine or ten; the
// catalogue's twenty are the tops that flower, of which there are about thirty
// here), its heads to a dome (about ninety), the late one's to a plume (about
// three hundred and seventy; 9567301's, some five centimetres shorter, shows
// by eye a hundred and thirty on its near side), and their colours. A head of theirs is under
// a centimetre across and is drawn in about twenty-five triangles (`tinyHead`):
// at a large head's sixty a plant could carry only a third of them, and its
// branches showed like the teeth of a comb.

(function () {
  // `top`: its radius and how far it domes (a share of the radius), the
  // branches under it and the heads on it (each: whole, light), one head's
  // size (m), how far down the stem the branches leave it.
  // `stems`: whole, its other variant, light. `out`, `lean`: how far apart the
  // stems stand (a share of the width) and lean.
  const KINDS = {
    'achillea borealis': {
      skin: 'pubescent', head: 'yarrow', green: '#6f9066', stems: [7, 6, 4], out: 0.24, lean: 0.14, thick: 0.0018, locks: 90,
      top: { rad: 0.036, dome: 0.28, branches: [12, 4], heads: [112, 7], size: 0.0034, reach: 0.12 },
      ray: '#f8f8f1', mid: '#d6cea2', bud: '#c8d0b0', seed: '#b8a682', dry: '#6c5b47', stem: '#8ba07c' },
    'solidago rigida': {
      head: 'goldenrod', green: '#7f9a76', stems: [4, 3, 2], out: 0.18, lean: 0.08, thick: 0.0032,
      top: { rad: 0.05, dome: 0.45, branches: [12, 4], heads: [100, 7], size: 0.0054, reach: 0.14 },
      ray: '#f5c91f', mid: '#dfa618', bud: '#b4c45c', seed: '#d6cfbc', dry: '#4e4338', stem: '#8c9c7c' },
    'eutrochium maculatum': {
      head: 'joepye', green: '#5f9440', stems: [5, 4, 3], out: 0.3, lean: 0.05, thick: 0.0045,
      top: { rad: 0.075, dome: 0.55, branches: [14, 4], heads: [130, 9], size: 0.007, reach: 0.1 },
      ray: '#dc9cb6', mid: '#f1dbe4', bud: '#a85c80', seed: '#cdbca8', dry: '#5d4a40', stem: '#5c3248' },
    'antennaria rosea': {
      head: 'pussytoes', green: '#8ea37f', stems: [8, 7, 5], out: 0.34, lean: 0.12, thick: 0.0009,
      top: { rad: 0.008, dome: 0.4, branches: [1, 1], heads: [7, 3], size: 0.006, reach: 0.05 },
      ray: '#d65870', mid: '#f6efe8', bud: '#c8687c', seed: '#eadfc8', dry: '#8f8672', stem: '#b9c2ae' },
  };
  // The elegant goldenrod (V4.51) is the stiff one's head on a plume, not a
  // flat top: `plume` is its length (m, and never more than a fifth of the
  // plant), its branches (whole, light) and the heads on its longest.
  KINDS['solidago lepida'] = {
    head: 'goldenrod', lite: true, green: '#6d964e', stems: [6, 5, 4], out: 0.3, lean: 0.07, thick: 0.0028,
    top: { rad: 0, dome: 0, branches: [1, 1], heads: [1, 1], size: 0.0046, reach: 0.1 },
    plume: { len: 0.19, branches: [16, 6], heads: 15 },
    ray: '#f2c41c', mid: '#dca818', bud: '#b6c65c', seed: '#d8d0bc', dry: '#4e4338', stem: '#7f9a5c' };
  // The prairie goldenrod (V4.52): a narrower plume (`spread` its branches'
  // length, `share` its own of the stem, `lean` how far they stand off), and `sparse`:
  // narrow leaves, the longest at the ground, few and small up the stem.
  KINDS['solidago missouriensis'] = {
    head: 'goldenrod', lite: true, sparse: true, green: '#789a56', stems: [5, 4, 3], out: 0.26, lean: 0.1, thick: 0.0022,
    top: { rad: 0, dome: 0, branches: [1, 1], heads: [1, 1], size: 0.0046, reach: 0.1 },
    plume: { len: 0.15, branches: [14, 5], heads: 14, spread: 0.6, share: 0.3, lean: 0.75 },
    ray: '#f3cf12', mid: '#d2ac05', bud: '#bcc85a', seed: '#d8d0bc', dry: '#51463a', stem: '#93a064' };
  // The late goldenrod (V4.74): the largest plume, on a tall plum-brown stem.
  // Its heads and the flat-topped one's are built small (`tiny`), because they
  // are what a plant carries a thousand of and what hides its branches.
  // `blade`: a stem's leaves (whole, light), a leaf's length (of the height, and
  // at most, m), its breadth, its teeth. In the plume, `gap`: from one head to
  // the next along a branch (m), three abreast; `tips`: the ends of its low
  // branches open last; `among`: leaves on its lowest part.
  KINDS['solidago gigantea'] = {
    head: 'goldenrod', tiny: true, green: '#639140', stems: [6, 6, 4], out: 0.32, lean: 0.07, thick: 0.0034,
    top: { rad: 0, dome: 0, branches: [1, 1], heads: [1, 1], size: 0.0044, reach: 0.1 },
    plume: { len: 0.175, branches: [20, 7], gap: 0.0027, spread: 0.84, share: 0.17, lean: 0.95, tips: true, among: 7 },
    blade: { n: [62, 14], len: 0.088, most: 0.13, wide: 0.2, teeth: 3, rows: 4 },
    ray: '#f5c900', mid: '#dfa800', bud: '#b9c232', seed: '#d8d0bc', dry: '#5a4c3e', stem: '#8a6658' };
  // The two of V5.15. In a `plume`, `stand`: how tall its stem is without it; `down`: this share of it, from the foot, opens
  // last. In `blade`, `spoons`: leaves at the ground (whole, light), their length (m) and breadth. `holds`: dead leaves on a dry stem.
  KINDS['solidago glutinosa'] = {
    head: 'goldenrod', cup: '#cfb52c', star: { cup: 0.55, rays: 9, florets: 11, wide: 0.52, per: 7 }, green: '#64904a', stems: [4, 4, 3], out: 0.26, lean: 0.12, thick: 0.0019,
    top: { rad: 0, dome: 0, branches: [1, 1], heads: [1, 1], size: 0.0046, reach: 0.1 },
    plume: { len: 0.17, branches: [24, 7], heads: 5, spread: 0.27, share: 0.5, stand: 0.5, lean: 0.85, down: 0.3 },
    blade: { n: [12, 5], len: 0.15, most: 0.05, wide: 0.2, teeth: 2, spoons: [6, 3, 0.075, 0.3] },
    ray: '#fbd012', mid: '#eab008', bud: '#c2c23a', seed: '#d9cdb8', dry: '#6a5540', stem: '#7d6f4c' };
  KINDS['solidago altissima'] = {
    head: 'goldenrod', tiny: true, skin: 'pubescent', green: '#6b9150', stems: [6, 5, 4], out: 0.3, lean: 0.07, thick: 0.0036, holds: 26,
    top: { rad: 0, dome: 0, branches: [1, 1], heads: [1, 1], size: 0.0047, reach: 0.1 },
    plume: { len: 0.23, branches: [23, 8], gap: 0.003, spread: 0.78, share: 0.19, lean: 1.12, tips: true, among: 8 },
    blade: { n: [70, 15], len: 0.075, most: 0.115, wide: 0.15, teeth: 0, rows: 5 },
    ray: '#f3bb08', mid: '#dc9a00', bud: '#c0bd3a', seed: '#d6bfa8', dry: '#6b5038', stem: '#8c9c6a' };
  // The flat-topped goldenrod (V4.74): each stem's `sides`, its branches (whole,
  // light), where on it they leave, how far they lean, their tops' size beside
  // the stem's own, and their leaves. `knot`: its heads sit on a top in knots
  // of so many, each knot on one stalk; `bow`: how far a top's own branches bow
  // outward on their way.
  KINDS['euthamia graminifolia'] = {
    head: 'goldenrod', tiny: true, cupped: true, green: '#5d8d3a', stems: [10, 9, 4], out: 0.36, lean: 0.13, thick: 0.002,
    top: { rad: 0.034, dome: 0.5, branches: [11, 2], heads: [115, 5], size: 0.0044, reach: 0.055, knot: 5, bow: 0.06 },
    sides: { n: [2, 2], from: 0.64, to: 0.9, lean: 0.55, scale: 0.82, leaves: [17, 3] },
    blade: { n: [72, 14], len: 0.085, most: 0.078, wide: 0.095, teeth: 0, par: true },
    ray: '#f5c500', mid: '#e2a400', bud: '#b3c44e', seed: '#cdb592', dry: '#5a4838', stem: '#7a944a' };
  // The littleleaf pussytoes (V4.58): the pink one in white, smaller in the
  // leaf and closer everywhere. `mat`: its rosettes (whole, light), the leaves
  // of each, a leaf's length (m, and of the width), its breadth, the steps
  // along it and how low it is held; `cauline`: a stem's leaves, their length and breadth (m);
  // `fluff`: a larger, doubled tuft on each head.
  KINDS['antennaria microphylla'] = {
    head: 'pussytoes', green: '#a3b2a2', stems: [12, 11, 6], out: 0.36, lean: 0.12, thick: 0.0008, locks: 45,
    top: { rad: 0.0075, dome: 0.5, branches: [1, 1], heads: [12, 4], size: 0.007, reach: 0.05 },
    ray: '#dcd9b4', mid: '#f7f5e8', bud: '#cfd0b2', seed: '#efe7d2', dry: '#8f8672', stem: '#c3cab9',
    fluff: true, mat: { n: [105, 26], per: [12, 5], leaf: [0.013, 0.045], wide: 0.42, rows: 3, el: 0.12 }, cauline: [9, 0.01, 0.0022] };
  // The field pussytoes (V4.58). `rosettes`: how many (whole, the other
  // variant, light), the leaves of each, a leaf's length (m, and of the width)
  // and breadth, the wool beneath, the runners. `sexes`: variant 0 is a male
  // plant, its heads buttons with pins (`pin`: an anther's colour and its
  // tip's); variant 1 a female, its heads brushes.
  KINDS['antennaria neglecta'] = {
    head: 'pussytoes', green: '#7f9471', stems: [9, 8, 5], out: 0.3, lean: 0.14, thick: 0.001, locks: 60,
    top: { rad: 0.006, dome: 0.5, branches: [1, 1], heads: [6, 3], size: 0.0075, reach: 0.05 },
    ray: '#cfd6c0', mid: '#f7f6f2', bud: '#c9cdb6', seed: '#e3d3c0', dry: '#8f8672', stem: '#a58f96',
    fluff: true, sexes: true, pin: ['#8a3c31', '#d9a23a'], cauline: [6, 0.016, 0.003],
    rosettes: { n: [24, 22, 9], per: [9, 4], leaf: [0.034, 0.1], wide: 0.36, under: '#e9ece4', runner: '#b9a6a2' } };
  // The small-leaved everlasting (V4.80): the field one's rosettes, smaller and in silver
  // wool on both faces (`felt`: the steps along such a leaf). `papery`: heads drawn large
  // (`paperyHead`): how long one is for its half breadth, its scales' colour at the
  // foot and at their ends, the tinge in its wool, its locks and the hairs off it.
  // `locks` of its own: how many lie up a stem, all round it (the others' stems have a
  // fringe down one side, which from a step away can break into a row of white dots).
  KINDS['antennaria parvifolia'] = {
    head: 'pussytoes', green: '#98a59c', stems: [9, 8, 5], out: 0.32, lean: 0.16, thick: 0.0009, locks: 30,
    top: { rad: 0.0058, dome: 0.5, branches: [1, 1], heads: [7, 3], size: 0.0027, reach: 0.05, fan: 1.3 },
    papery: { long: 3.1, foot: '#8f8a52', scale: '#e9e2cf', blush: '#d3aca2', locks: 60, hairs: 9 },
    ray: '#f3efe6', mid: '#f8f6f0', bud: '#ddd8c4', seed: '#d6ae9a', dry: '#8f8672', stem: '#c6bd76', cauline: [6, 0.011, 0.0024],
    rosettes: { n: [38, 36, 11], per: [10, 4], leaf: [0.025, 0.088], wide: 0.34, under: '#ccd3cc', runner: '#99857a', felt: 7 } };
  // The showy pussytoes (V4.80): the tall one, and no mat. `tufts`: long silver lances
  // standing about its stems' feet: how many (whole, the other variant, light), the
  // leaves of each, a leaf's length (m, and of the height) and breadth; `under`, what
  // lies on their under faces. `cauline`'s fourth: how much shorter its leaves are at a
  // stem's top. In `papery`: a male head's open `cups` and `pins`; a female's `silk`,
  // how `slim` she is, and how long her brush is in seed for its length in flower
  // (`brush`), when the knot, `tight` till then, falls open (`flop`).
  KINDS['antennaria pulcherrima'] = {
    head: 'pussytoes', sexes: true, green: '#84a092', under: ['#dbe4da', 0.75], stems: [5, 4, 3], out: 0.26, lean: 0.12, thick: 0.0023, locks: 110,
    top: { rad: 0.0135, dome: 0.6, branches: [4, 2], heads: [10, 3], size: 0.0052, reach: 0.07, fan: 1.0, flop: 2.6, tight: 0.8 },
    papery: { long: 2.2, foot: '#553a26', scale: '#e6d3b8', blush: '#c5a27f', locks: 170, hairs: 12, cups: 48, pins: 18, brush: 1.75, silk: '#ddd5a2', slim: 0.84 },
    pin: ['#6f4430', '#f0e2cd'], ray: '#efe9cf', mid: '#faf9f3', bud: '#d5cd9f', seed: '#efeae2', dry: '#8a7c68', stem: '#dcdfd3',
    cauline: [12, 0.052, 0.0062, 0.74], tufts: { n: [16, 15, 5], per: [6, 3], leaf: [0.13, 0.33], wide: 0.155 } };
  // The tall showy yarrow (V4.80): a flat top in bunches, its heads large enough to
  // count. `face`: a head's rays, the open cups on its disc, its bracts standing out
  // in seed, its anthers' colour. `comb`: its leaves, by the numbers of `blade`.
  // In `sides`, `even`: the branches higher up lean out further, so that all their
  // tops end as far from the middle one; `later`: how many of those open last;
  // `thick`: a branch's, of the stem's. In `top`, `fan`: how far its outer heads face
  // out. `shoots`: short leafy ones with no flower (whole, light).
  KINDS['achillea alpina'] = {
    head: 'yarrow', face: { rays: 7, cups: 11, burr: 22, gold: '#d99a14' }, green: '#5a7350', stems: [5, 5, 4], shoots: [5, 1], out: 0.27, lean: 0.12, thick: 0.0023,
    top: { rad: 0.0146, dome: 0.5, branches: [6, 2], heads: [19, 3], size: 0.0026, reach: 0.055, fan: 0.95 },
    sides: { n: [5, 3], from: 0.79, to: 0.93, lean: 0.36, scale: 0.74, leaves: [2, 1], even: true, later: 1, thick: 0.62 },
    comb: { n: [22, 9], len: 0.125, most: 0.08, wide: 0.125, teeth: 18 },
    ray: '#f4f4ec', mid: '#cfc292', bud: '#a9b487', seed: '#a67442', dry: '#6a5848', stem: '#647a4c' };
  let T = KINDS['achillea borealis'];
  let V = 0;                             // the variant being built: a field pussytoes' sex
  function colours() {
    if (!T.C) {
      T.C = { ray: handRgb(T.ray), mid: handRgb(T.mid), bud: handRgb(T.bud), seed: handRgb(T.seed),
              dry: handRgb(T.dry), stem: handRgb(T.stem), cup: handRgb(T.cup || '#9fae62'), wool: handRgb('#f2f2ec') };
      if (T.pin) { T.C.pin0 = handRgb(T.pin[0]); T.C.pin1 = handRgb(T.pin[1]); }
      if (T.face) T.C.gold = handRgb(T.face.gold);
      if (T.papery) for (const k of ['foot', 'scale', 'blush', 'silk']) T.C[k] = handRgb(T.papery[k] || T.ray);
      if (T.rosettes) { T.C.under = handRgb(T.rosettes.under); T.C.runner = handRgb(T.rosettes.runner); }
    }
    return T.C;
  }

  // A head a few millimetres across, of which a plant carries two or three
  // thousand (V4.74). Twenty triangles, where the others' is sixty: a cup; and on
  // it, for the late goldenrod, a face with its rays in one piece, so that a
  // plume of them is gold right through; for the flat-topped one, whose pale
  // sticky cup is most of its head, a brush of florets, each wide at its end.
  function tinyHead(B, o, ax, s, state, dry, rnd) {
    const C = colours(), gone = state === 'seed' || state === 'spent', top = _hdAdd(o, _hdMul(ax, s * 0.95));
    const shut = state === 'bud', a0 = dry ? C.dry : gone ? handMix(C.seed, C.dry, 0.45) : shut ? C.bud : handMix(C.cup, C.ray, T.cupped ? 0.1 : 0.45);
    const a1 = dry ? C.dry : gone ? C.seed : shut ? handMix(C.bud, C.ray, 0.35) : handMix(C.cup, C.ray, T.cupped ? 0.55 : 0.9);
    handLathe(B.pig, o, ax, shut ? [[0, s * 0.14], [s * 0.6, s * 0.32]] : [[0, s * 0.14], [s * 0.95, s * (T.cupped ? 0.33 : 0.4)]], shut ? 4 : 3,
              (k) => handLit(k < 0.5 ? a0 : a1, 0.3));
    if (shut) { handStar(B.pig, _hdAdd(o, _hdMul(ax, s * 1.1)), ax, 0, 4, [s * 0.32, -s * 0.5], null, handLit(a1, 0.3), handLit(a1, 0.3)); return; }
    if (gone) {
      const up = _hdTurn(_hdPerp(ax), ax, rnd() * 3.14);
      handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, s * 0.7)), ax, up, {
        len: s * 1.9, wid: s * 2.4, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => handLit(dry ? handMix(C.dry, C.seed, 0.75) : C.seed, 0.9) });
      return;
    }
    const turn = rnd() * 6;
    if (T.cupped) {
      const from = _hdSub(top, _hdMul(ax, s * 0.12));
      for (let j = 0; j < 14; j++) {
        const d = handRing(ax, turn + j * 2.39996, 0.2 + 1.15 * Math.sqrt(j / 14) + 0.15 * rnd()).t;
        handSliver(B.pig, from, d, _hdTurn(_hdPerp(d), d, turn * j), s * (0.8 + 0.4 * rnd()), s * 0.25, 1, handLit(C.mid, 0.4), handLit(C.ray, 0.65));
      }
      return;
    }
    handStar(B.pig, _hdAdd(top, _hdMul(ax, s * 0.18)), ax, turn, 10, [s * (0.95 + 0.2 * rnd()), s * (0.1 + 0.4 * rnd())], [s * 0.5, 0],
             handLit(handMix(C.mid, C.ray, 0.4), 0.5), handLit(C.ray, 0.75), 0.24);
  }

  // A ray as broad as it is long, two round lobes at its end: five triangles, its
  // middle line a little sunk. From `p` along `t`, `side` across it, `up` its face.
  function lobed(part, p, t, side, up, len, wid, c0, c1) {
    const at = part.pos.length / 3;
    for (const [x, u, z] of [[0.92, 0, -0.12], [0, -0.3, 0], [0.62, -0.5, 0.03], [1, -0.22, 0], [1, 0.22, 0], [0.62, 0.5, 0.03], [0, 0.3, 0]]) {
      _hdVert(part, _hdAdd(p, _hdAdd(_hdMul(t, len * x), _hdAdd(_hdMul(side, wid * u), _hdMul(up, wid * z)))), x ? c1 : c0, 9, 0);
    }
    part.idx.push(at, at + 2, at + 3, at, at + 1, at + 2, at, at + 6, at + 1, at, at + 5, at + 6, at, at + 4, at + 5);
  }

  // The tall showy yarrow's head, `s` its disc's radius: a green cup; a dome of
  // florets, each a little open cup; and round it short broad rays, held level with
  // air between them. In seed its bracts stand out stiff and rust-brown, a rosette.
  function showyHead(B, o, ax, s, state, dry, rnd) {
    const C = colours(), F = T.face, P = B.pig, turn = rnd() * 6, old = state === 'spent', rim = _hdAdd(o, _hdMul(ax, s * 1.6));
    if (state === 'seed') {
      const a = dry ? handMix(C.dry, C.seed, 0.45) : C.seed, heart = _hdAdd(o, _hdMul(ax, s * 0.7));
      handLathe(P, o, ax, [[0, s * 0.2], [s * 0.7, s * 0.62], [s * 1.5, s * 0.3]], 5, () => handLit(_hdMul(a, 0.6), 0.2));
      for (let j = 0; j < F.burr; j++) {
        const q = Math.sqrt((j + 0.5) / F.burr), f = handRing(ax, turn + j * 2.39996, 0.1 + 1.45 * q), v = 0.78 + 0.4 * rnd();
        handKite(P, heart, f.t, _hdCross(f.t, f.n), s * (1.3 - 0.1 * q + 0.15 * rnd()), s * 0.42, 0.7, handLit(_hdMul(a, v), 0.5), handLit(_hdMul(a, v * 1.25), 0.6));
      }
      return;
    }
    const cup = handMix(C.stem, C.cup, 0.5);
    if (state === 'bud') {
      handLathe(P, o, ax, [[0, s * 0.22], [s * 0.7, s * 0.74], [s * 1.35, s * 0.6], [s * 1.65, 0]], 7, (k, j) => handLit(handMix(cup, C.bud, k * 0.9 + 0.3 * Math.sin(j * 3)), 0.3));
      return;
    }
    handLathe(P, o, ax, [[0, s * 0.3], [s * 1.6, s * 0.98]], 7, (k, j) => handLit(handMix(cup, C.bud, 0.7 * k + 0.25 * Math.sin(j * 3)), 0.3));
    const disc = old ? handMix(C.mid, C.seed, 0.3) : C.mid, pit = handMix(disc, handMix(C.cup, C.dry, 0.7), old ? 0.95 : 0.75);
    handStar(P, _hdAdd(rim, _hdMul(ax, s * 0.85)), ax, turn, 8, [s * 1.02, -s * 0.87], null, handLit(pit, 0.3), handLit(pit, 0.3));
    const n = F.cups - (old ? 2 : 0), many = F.rays - (old ? 2 : 1) + Math.floor(rnd() * 3);
    for (let j = 0; j < n; j++) {
      const q = Math.sqrt((j + 0.5) / n), f = handRing(ax, turn + j * 2.39996, 1.2 * q);
      const p = _hdAdd(rim, _hdAdd(_hdMul(f.r, s * 0.84 * q), _hdMul(ax, s * (0.95 - 0.8 * q * q))));
      handStar(P, p, f.t, j, 5, [s * 0.32, s * 0.2], null, handLit(!old && j < 6 && rnd() < 0.3 ? C.gold : pit, 0.3), handLit(_hdMul(disc, 0.96 + 0.1 * rnd()), 0.5));
    }
    for (let j = 0; j < many; j++) {
      const f = handRing(ax, turn + (j + 0.4 * rnd()) * 6.2832 / many, 1.5 + (old ? 0.5 : 0.25) * rnd()), v = (old ? 0.86 : 0.94) + 0.06 * rnd();
      lobed(P, _hdAdd(rim, _hdMul(f.r, s * 0.8)), f.t, _hdCross(f.n, f.t), f.n, s * (old ? 0.76 : 0.94) * (0.88 + 0.22 * rnd()), s * (old ? 0.7 : 0.84), handLit(_hdMul(handMix(C.ray, C.bud, 0.35), v), 0.5), handLit(_hdMul(C.ray, v), 0.75));
    }
  }

  // A pussytoes' head drawn large, `s` its half breadth: papery scales, one over
  // another, about its foot; out of them a blunt barrel of wool, streaked, with a
  // soft top and fine hairs standing off it. In seed the wool is a loose brush.
  function paperyHead(B, o, ax, s, state, dry, rnd) {
    const C = colours(), Q = T.papery, P = B.pig, turn = rnd() * 6, gone = state === 'seed', shut = state === 'bud', old = gone || state === 'spent';
    const male = T.sexes && !V, ball = male && !shut && !gone;
    if (T.sexes && V) s *= Q.slim;
    const wool = dry ? handMix(C.dry, C.seed, 0.5) : gone ? C.seed : shut ? C.bud : old ? handMix(C.ray, C.seed, 0.6) : Q.silk ? C.silk : C.ray;
    const foot = dry ? handMix(C.foot, C.dry, 0.6) : C.foot, tip = dry ? handMix(C.dry, C.scale, 0.4) : old ? handMix(C.scale, C.seed, 0.4) : C.scale;
    const blush = dry ? C.dry : shut ? handMix(C.bud, C.blush, 0.4) : C.blush, L = s * Q.long * (shut ? 0.72 : gone ? (male ? 0.85 : Q.brush || 1.05) : 1), up = (h) => _hdAdd(o, _hdMul(ax, L * h));
    if (ball) {
      // A male's: a ball of florets packed close, each a small cup with a dark pit, and
      // out of them its anthers like pins. Spent, it is brown, and the pins are gone.
      const m = _hdAdd(o, _hdMul(ax, s)), pale = old ? handMix(C.blush, C.dry, 0.2) : C.ray, pit = handMix(C.pin0, C.cup, old ? 0 : 0.35);
      handLathe(P, o, ax, [[0, s * 0.35], [s * 0.4, s * 0.76], [s, s * 0.94], [s * 1.62, s * 0.72], [s * 1.92, 0]], 8, (k) => handLit(k < 0.3 ? handMix(foot, blush, k * 3) : _hdMul(handMix(pale, blush, 0.45), 0.8), 0.3));
      for (let j = 0; j < Q.cups + Q.pins; j++) {
        const cup = j < Q.cups, q = cup ? j : j - Q.cups + 0.4 * rnd(), c = 1 - 1.35 * (q + 0.5) / (cup ? Q.cups : Q.pins), r = handRing(ax, turn + q * 2.39996, 0.5).r;
        const n = _hdAdd(_hdMul(ax, c), _hdMul(r, Math.sqrt(1 - c * c)));
        if (cup) handStar(P, _hdAdd(m, _hdMul(n, s * 0.9)), n, j, 5, [s * 0.225, s * 0.21], null, handLit(handMix(pale, pit, 0.35), 0.3), handLit(_hdMul(pale, (old ? 0.8 : 0.94) + (old ? 0.4 : 0.12) * rnd()), 0.6));
        if (cup) handStar(P, _hdAdd(m, _hdMul(n, s * 0.92)), n, j, 5, [s * 0.14, s * 0.13], null, handLit(_hdMul(pit, 0.6), 0.1), handLit(handMix(pit, pale, 0.12), 0.25));
        else if (!old) handLathe(P, _hdAdd(m, _hdMul(n, s * 0.9)), n, [[0, s * 0.055], [s * 0.3, s * 0.06], [s * (0.48 + 0.16 * rnd()), s * 0.065]], 3, (k) => handLit(k < 0.8 ? C.pin0 : C.pin1, 0.4));
      }
    } else if (male && gone) {
      // Gone by, a goblet: a scaly foot, a ring of white blunt scales spread at its
      // brim, and in it a low dome of white bristles with a few brown threads.
      handLathe(P, o, ax, [[0, s * 0.36], [s * 0.7, s * 0.66], [s * 1.5, s * 0.84], [s * 1.7, 0]], 7, (k) => handLit(k > 0.85 ? handMix(C.pin0, blush, 0.6) : handMix(foot, handMix(blush, C.mid, 0.4), Math.min(1, k * 1.7)), 0.35));
      for (let j = 0; j < 90; j++) {
        const brim = j < 10, thread = j > 79, q = brim ? 1 : Math.sqrt(thread ? rnd() : (j - 9.5) / 70), r = handRing(ax, turn + (brim ? j * 0.6283 : j * 2.39996), 0.8 * q).t, v = 0.9 + 0.12 * rnd();
        const f = handRing(brim ? r : _hdUnit(_hdAdd(ax, _hdMul(r, q))), rnd() * 6.2832, (brim ? 0.1 : 0.65) * rnd()), side = _hdCross(f.n, f.t), c1 = handLit(_hdMul(C.mid, v * (dry ? 0.8 : 1)), 0.75);
        const p = _hdAdd(o, _hdAdd(_hdMul(ax, s * (brim ? 1.15 : 1.62 - 0.25 * q * q)), _hdMul(handRing(ax, turn + (brim ? j * 0.6283 : j * 2.39996), 1.571).t, s * 0.76 * q)));
        if (brim) lobed(P, p, f.t, side, f.n, s * (0.85 + 0.2 * rnd()), s * 0.56, handLit(_hdMul(blush, v), 0.4), c1);
        else if (thread) handSliver(P, p, f.t, side, s * (0.75 + 0.2 * rnd()), s * 0.09, 0, handLit(C.pin0, 0.3), handLit(C.blush, 0.3));
        else handKite(P, p, f.t, side, s * (0.55 + 0.2 * rnd()), s * 0.2, 0.75, handLit(_hdMul(blush, v), 0.4), c1);
      }
    } else if (Q.silk) {
      // A female's, and any bud: a blunt brush of fine silk standing in its scales. In
      // seed it is long and flares, the brown threads of its florets in it.
      const a = s * 0.8, core = gone ? 0.6 : 0.76, silky = handMix(blush, wool, 0.6);
      handLathe(P, o, ax, [[0, s * 0.4], [L * 0.2, a], [L * core, a * 0.97], [L * (core + (gone ? 0.08 : 0.12)), 0]], 8, (k) => handLit(k < 0.25 ? handMix(foot, blush, k * 4) : silky, 0.45));
      for (let j = 0; j < Q.locks; j++) {
        const side = j % 5 < 3, q = side ? 1 : Math.sqrt(rnd()), f = handRing(ax, turn + j * 2.39996, q * (gone ? 0.26 : side ? 0.05 : 0.6 * rnd())), h = side ? 0.12 + 0.5 * rnd() : core, v = 0.92 + 0.12 * rnd();
        handSliver(P, _hdAdd(up(h), _hdMul(f.r, a * (side ? 1.01 : 0.95 * q))), f.t, _hdCross(f.t, f.n), L * (side ? Math.min(0.42, 0.97 - h) : (1 - core) * (1.04 - 0.22 * q * q)) * (0.9 + 0.2 * rnd()), s * 0.17, 0,
                   handLit(_hdMul(gone && j % 5 === 0 ? handMix(C.pin0, blush, 0.4) : side ? handMix(blush, wool, 0.3 + 0.6 * rnd()) : wool, v), 0.5), handLit(_hdMul(side ? wool : handMix(wool, C.mid, 0.6), v), side ? 0.75 : 0.95));
      }
    } else {
      const a = s * 0.94, b = L * 0.48, under = handMix(blush, wool, 0.55);
      handLathe(P, o, ax, [[0, s * 0.4], [b * 0.45, a * 0.84], [b, a * 0.94], [b * 1.6, a * 0.76], [b * 1.94, 0]], 6, (k) => handLit(_hdMul(k < 0.3 ? handMix(foot, blush, k * 3) : under, 0.9), 0.4));
      for (let j = 0; j < Q.locks; j++) {
        // The wool: short locks laid over the barrel from the scales to its top, each
        // pointing up it and a little off it; at the very top they stand.
        const c = 1 - 1.4 * (j + 0.5) / Q.locks, sn = Math.sqrt(1 - c * c), r = handRing(ax, turn + j * 2.39996, 0.5).r, v = 0.93 + 0.12 * rnd();
        const n = _hdUnit(_hdAdd(_hdMul(ax, c / b), _hdMul(r, sn / a))), t = _hdUnit(_hdSub(_hdMul(ax, b * sn), _hdMul(r, a * c)));
        const off = 0.22 + 1.15 * (1 - sn) + (gone ? 0.35 * rnd() : 0), d = _hdAdd(_hdMul(t, Math.cos(off)), _hdMul(n, Math.sin(off)));
        handSliver(P, _hdAdd(o, _hdAdd(_hdMul(ax, b * (1 + 0.94 * Math.sign(c) * Math.pow(Math.abs(c), 0.8))), _hdMul(r, a * 0.92 * Math.pow(sn, 0.7)))), d, _hdUnit(_hdCross(d, n)),
                   s * (gone ? 1.25 : 0.85) * (0.75 + 0.5 * rnd()), s * 0.44, 0, handLit(_hdMul(handMix(blush, wool, 0.2 + 0.6 * rnd()), v), 0.5), handLit(_hdMul(wool, v * 1.03), 0.75));
      }
    }
    for (let j = 0; j < 15; j++) {
      // Two rings of scales, the upper ones broad and blunt.
      const low = j < 7, f = handRing(ax, turn + j * 6.2832 / (low ? 7 : 8) + 0.2 * rnd(), (low ? 0.6 : 0.3) + 0.2 * rnd() + (old ? 0.2 : 0)), v = 0.88 + 0.2 * rnd();
      const p = _hdAdd(up(low ? 0.03 : 0.12), _hdMul(f.r, s * (low ? 0.42 : 0.66)));
      if (low) handKite(P, p, f.t, _hdCross(f.t, f.n), s * 1.0, s * 0.72, 0.6, handLit(_hdMul(foot, v), 0.3), handLit(_hdMul(handMix(foot, tip, 0.7), v), 0.5));
      else lobed(P, p, f.t, _hdCross(f.n, f.t), f.n, s * (0.85 + 0.25 * rnd()), s * 0.6, handLit(_hdMul(handMix(foot, tip, 0.35), v), 0.4), handLit(_hdMul(tip, v), 0.6));
    }
    if (shut || male) return;
    for (let j = 0; j < 2; j++) {
      handSheet(B.fuzz, up(gone ? 0.6 : 0.66), ax, j ? _hdCross(ax, _hdPerp(ax)) : _hdPerp(ax), { len: L * (gone ? 0.78 : 0.5), wid: s * (gone ? 3.6 : 2.7), rows: 1, cols: 1,
        profile: () => 1, uv: HAND_TUFT, col: () => handLit(dry ? C.seed : handMix(wool, C.mid, Q.silk && !old ? 0.2 : 0.5), 0.9) });
    }
    for (let j = 0; j < (Q.silk && !gone ? 0 : Q.hairs); j++) {
      const f = handRing(ax, turn + j * 2.39996, 0.45 + 0.7 * rnd());
      handSliver(P, _hdAdd(up(0.45 + 0.45 * rnd()), _hdMul(f.r, s * 0.8)), f.t, _hdCross(f.t, f.n), s * (gone ? 1.7 : 1.1) * (0.7 + 0.5 * rnd()), s * 0.09, 0, handLit(C.mid, 0.8), handLit(C.mid, 0.9));
    }
  }

  // One head at `o` facing `ax`, `s` its size. `state`: 'bud', 'open',
  // 'spent' or 'seed'.
  function head(B, o, ax, s, state, dry, rnd, knob) {
    if (T.tiny && B.whole()) { tinyHead(B, o, ax, s, state, dry, rnd); return; }
    if (T.face && B.whole()) { showyHead(B, o, ax, s, state, dry, rnd); return; }
    if (T.papery && B.whole()) { paperyHead(B, o, ax, s, state, dry, rnd); return; }
    const C = colours(), kind = T.head, whole = B.whole();
    const gone = state === 'seed' || state === 'spent';
    const body = dry ? C.dry : gone ? C.seed : state === 'bud' ? C.bud : C.ray;
    if (!whole) {
      // Far off the heads are a few knobs of their colour that fill the top.
      handLathe(B.pig, o, ax, [[-knob * 0.3, knob * 0.6], [0, knob], [knob * 0.5, 0]], 5, () => handLit(body, 0.3));
      return;
    }
    if (kind === 'pussytoes' && T.sexes && !V) {
      // The field pussytoes' male head: a white button, its dark anthers
      // standing out of it like pins. Spent, it withers where it is.
      const r = s * 0.5;
      handLathe(B.pig, o, ax, [[0, 0], [r * 0.12, r * 0.55], [r * 0.5, r * 0.95], [r, r * 0.85], [r * 1.35, r * 0.45], [r * 1.5, 0]], 7,
                (k) => handLit(dry ? C.dry : gone ? C.seed : state === 'bud' ? C.bud : handMix(C.ray, C.mid, Math.min(1, k * 2.6)), 0.4));
      for (let j = 0; state === 'open' && j < 12; j++) {
        const d = handRing(ax, j * 2.39996 + rnd(), 0.15 + 1.1 * Math.sqrt((j + 0.5) / 12)).t;
        handLathe(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, r * 0.75), _hdMul(d, r * 0.7))), d, [[0, r * 0.07], [r * 0.42, r * 0.085], [r * 0.52, 0]], 3,
                  (k) => handLit(handMix(C.pin0, C.pin1, k * k), 0.3));
      }
      return;
    }
    if (kind === 'pussytoes') {
      // An egg of papery bracts, rose below and white at the tip; a tuft on top.
      const fl = T.fluff ? 1.5 : 1, tall = T.sexes ? 1.3 : 1;        // a female field pussytoes' head is a taller brush
      handLathe(B.pig, o, ax, handEgg(s * tall, s * 0.38, 4, 0.8, 0.8), 6,
                (k) => handLit(dry ? C.dry : gone ? handMix(C.seed, C.mid, k) : handMix(C.ray, C.mid, Math.pow(k, 1.3)), 0.4));
      for (let j = 0; j < 6; j++) {
        const f = handRing(ax, j * 1.047 + rnd(), 0.5);
        handSheet(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, s * 0.5 * tall), _hdMul(f.r, s * 0.3))), f.t, f.n, {
          len: s * 0.5, wid: s * 0.3, rows: 1, cols: 1, profile: handOutline(0.4, 0.8, 0.8, 1),
          col: () => handLit(dry ? C.dry : C.mid, 0.6) });
      }
      if (state !== 'bud') {
        handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, s * 0.8 * tall)), ax, _hdPerp(ax), {
          len: s * (gone ? 1.1 : 0.45) * fl, wid: s * (gone ? 1.3 : 0.6) * fl, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
          col: () => handLit(dry ? C.seed : C.mid, 0.9) });
        if (T.fluff) {
          // The same tuft seen from the side: a head is soft all round.
          handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, s * 0.8 * tall)), ax, _hdCross(ax, _hdPerp(ax)), {
            len: s * (gone ? 1.1 : 0.45) * fl, wid: s * (gone ? 1.3 : 0.6) * fl, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
            col: () => handLit(dry ? C.seed : gone ? C.seed : C.mid, 0.9) });
        }
      }
      return;
    }
    if (kind === 'joepye') {
      // A narrow cup of bracts, threads standing out of it.
      handLathe(B.pig, o, ax, [[0, s * 0.14], [s * 0.3, s * 0.27], [s * 0.9, s * 0.25], [s, s * 0.1]], 5,
                (k) => handLit(dry ? C.dry : gone ? C.seed : handMix(C.bud, C.ray, 0.3 + 0.7 * k), 0.35));
      if (state !== 'bud') {
        for (let j = 0; j < 2; j++) {
          handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, s * 0.8)), ax, _hdTurn(_hdPerp(ax), ax, rnd() * 6 + j * 1.571), {
            len: s * (gone ? 1.3 : 1.1), wid: s * (gone ? 1.9 : 1.7), rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
            col: () => handLit(dry ? C.seed : gone ? C.seed : handMix(C.ray, C.mid, 0.55), 0.9) });
        }
      }
      return;
    }
    if (state === 'bud' || gone) {
      // Shut, a bead; gone to seed, the bead and its brush.
      handLathe(B.pig, o, ax, handEgg(s * (kind === 'yarrow' ? 1.0 : 1.3), s * 0.42, 3, 0.8, 0.8), 4, () => handLit(dry ? C.dry : body, 0.3));
      if (gone && kind === 'goldenrod') {
        handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, s * 0.9)), ax, _hdPerp(ax), {
          len: s * 1.5, wid: s * 2, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => handLit(!dry ? C.seed : T.star ? handMix(C.dry, C.seed, 0.75) : C.dry, 0.9) });
      }
      return;
    }
    if (kind === 'yarrow') {
      // Five round rays about a cream middle.
      for (let j = 0; j < 5; j++) {
        const f = handRing(ax, j * 1.2566 + rnd() * 0.3, 1.3);
        handSheet(B.pig, o, f.t, f.n, { len: s, wid: s * 1.3, rows: 1, cols: 1, profile: handOutline(0.62, 0.55, 0.4, 1),
                                        col: () => handLit(C.ray, 0.75) });
      }
      handLathe(B.pig, o, ax, [[0, s * 0.36], [s * 0.3, s * 0.38], [s * 0.5, 0]], 4, () => handLit(C.mid, 0.3));
      return;
    }
    // Goldenrod: a small cup, a few short rays, and a bristle of florets and styles; by its own numbers, `star`.
    const Q = T.star || { cup: 1, rays: T.lite ? 6 : 9, florets: T.lite ? 2 : 5, wide: 0.4, per: 5 }, nr = Q.rays, nf = Q.florets, top = _hdAdd(o, _hdMul(ax, s * 1.1 * Q.cup));
    handLathe(B.pig, o, ax, [[0, s * 0.2], [s * 0.9 * Q.cup, s * 0.45], [s * 1.15 * Q.cup, s * 0.4]], 4, (k) => handLit(handMix(C.cup, C.ray, k), 0.3));
    for (let j = 0; j < nr; j++) {
      const f = handRing(ax, j * 6.2832 / nr + rnd() * 0.3, 1.1 + 0.3 * rnd());
      handSheet(B.pig, top, f.t, f.n, { len: s * (0.85 + 0.3 * rnd()), wid: s * Q.wide, rows: 1, cols: 1,
                                        profile: handOutline(0.5, 0.6, 0.6, 1), col: () => handLit(C.ray, 0.7) });
    }
    for (let j = 0; j < nf; j++) {
      const d = handRing(ax, j * 2.39996, 0.15 + 0.4 * (j / Q.per)).t;
      handLathe(B.pig, top, d, [[0, s * 0.1], [s * 0.45, s * 0.12], [s * 0.6, 0]], 3, () => handLit(C.mid, 0.4));
      handSheet(B.pig, _hdAdd(top, _hdMul(d, s * 0.5)), d, _hdPerp(d), { len: s * 0.55, wid: s * 0.07, rows: 1, cols: 1,
                                                                        profile: () => 1, col: () => handLit(C.ray, 0.5) });
    }
  }

  // A top: heads set close over one dome, in a sunflower's order so none is
  // crowded and none alone; under them the branches that leave the stem's last
  // stretch, each head on a short stalk from the nearest. `scale` under 1 is a
  // smaller side top.
  function top(B, pts, scale, what, dry, rnd) {
    const C = colours(), P = T.top, tip = handAlong(pts, 1), ax = tip.dir, rad = P.rad * scale * (V && P.tight || 1);
    const twig = dry ? C.dry : handMix(C.stem, C.ray, T.head === 'joepye' ? 0.5 : 0.15);
    const nb = Math.max(1, Math.round(B.n(P.branches[0], P.branches[1]) * (scale < 1 ? 0.6 : 1)));
    const ends = [];
    for (let b = 0; b < nb; b++) {
      const rr = nb > 1 ? rad * 0.92 * Math.sqrt((b + 0.5) / nb) : 0, r = handRing(ax, b * 2.39996 + 1, 1.571).t;
      const share = rad ? rr / rad : 0;
      const end = _hdAdd(tip.at, _hdAdd(_hdMul(r, rr), _hdMul(ax, rad * (0.3 - P.dome * share * share))));
      const from = handAlong(pts, 1 - P.reach * (0.2 + 0.8 * share)).at;
      const mid = _hdAdd(_hdLerp(from, end, 0.5), _hdAdd(_hdMul(r, rr * (P.bow == null ? 0.3 : P.bow)), _hdMul(ax, -rad * 0.12)));
      const bp = [];
      for (let i = 0; i <= B.n(3, 1); i++) {
        const x = i / B.n(3, 1);
        bp.push(_hdLerp(_hdLerp(from, mid, x), _hdLerp(mid, end, x), x));
      }
      handTube(B.pig, bp, T.thick * (P.knot ? 0.3 : 0.42), 3, handLit(twig, 0.15));
      ends.push(end);
    }
    const n = Math.max(1, Math.round(B.n(P.heads[0], P.heads[1]) * scale * scale));
    const knob = rad / Math.sqrt(n) * 1.25;
    if (P.knot && B.whole()) {
      // Knots of heads, each knot fanned out from the end of one stalk.
      const knots = Math.max(1, Math.round(n / P.knot)), line = handLit(twig, 0.15);
      for (let i = 0; i < knots; i++) {
        const rr = rad * Math.sqrt((i + 0.5) / knots), g = handRing(ax, i * 2.39996 + rnd() * 0.3, 1.571).t, share = rr / rad;
        const at = _hdAdd(tip.at, _hdAdd(_hdMul(g, rr), _hdMul(ax, rad * (0.5 - P.dome * share * share) + P.size * (rnd() - 0.5))));
        let best = ends[0], bd = Infinity;
        for (const e of ends) { const dd = _hdLen(_hdSub(e, at)); if (dd < bd) { bd = dd; best = e; } }
        const v = _hdSub(at, best), l = _hdLen(v), face = _hdUnit(_hdAdd(ax, _hdMul(g, 0.45 * share)));
        if (l > 1e-5) handKite(B.pig, best, _hdMul(v, 1 / l), _hdPerp(v), l, 0.0012, 0.5, line, line);
        for (let j = 0; j < P.knot; j++) {
          const f = handRing(face, j * 2.39996 + i, 0.15 + 0.85 * Math.sqrt(j / P.knot)), s = P.size * (0.88 + 0.24 * rnd());
          head(B, _hdAdd(at, _hdAdd(_hdMul(f.t, P.size * 0.3), _hdMul(f.r, P.size * 1.15 * Math.sqrt(j / P.knot)))), f.t, s, what(i * P.knot + j), dry, rnd, 0);
        }
      }
      return;
    }
    for (let i = 0; i < n; i++) {
      const rr = rad * Math.sqrt((i + 0.5) / n), g = handRing(ax, i * 2.39996 + rnd() * 0.3, 1.571).t;
      const share = rad ? rr / rad : 0;
      const at = _hdAdd(tip.at, _hdAdd(_hdMul(g, rr), _hdMul(ax, rad * (0.55 - P.dome * share * share) + P.size * 0.5 * rnd())));
      if (B.whole() && n > 1) {
        let best = ends[0], bd = Infinity;
        for (const e of ends) { const dd = _hdLen(_hdSub(e, at)); if (dd < bd) { bd = dd; best = e; } }
        if (T.tiny) { const v = _hdSub(at, best), l = _hdLen(v); if (l > 1e-5) handKite(B.pig, best, _hdMul(v, 1 / l), _hdPerp(v), l, 0.0007, 0.5, handLit(twig, 0.15), handLit(twig, 0.15)); }
        else handTube(B.pig, [best, at], T.thick * 0.2, 3, handLit(twig, 0.15));
      }
      head(B, at, _hdUnit(_hdAdd(ax, _hdMul(g, ((V && what === STAGES.seed && P.flop) || P.fan || 0.45) * share))), P.size * (0.88 + 0.24 * rnd()),
           P.tight && !V && what === STAGES.flower ? (i || rnd() > 0.25 ? 'open' : 'spent') : what(i), dry, rnd, knob);      // (a male's middle head opens first: here and there it is brown)
    }
  }

  // A plume: the stem's top carries side branches all the way up it, longest
  // low down and shorter to the tip, each arching out and lined with heads
  // along its upper side. `gap`: how far along a branch the next head is; four
  // abreast, the middle ones highest, so that each branch is a thick soft finger.
  function plume(B, pts, what, dry, rnd) {
    const C = colours(), P = T.plume, tip = handAlong(pts, 1), twig = dry ? C.dry : P.gap ? handMix(C.bud, C.stem, 0.3) : handMix(C.stem, C.ray, 0.25);
    const long = Math.min(P.len, _hdLen(_hdSub(tip.at, pts[0])) * (P.share || 0.24)), nod = handDir(rnd() * 6.283, 0.7);
    const axis = handPath(tip.at, tip.dir, _hdUnit(_hdLerp(tip.dir, nod, 0.3)), long, B.n(6, 3), 1.6);
    handTube(B.pig, axis, P.gap ? (k) => T.thick * (0.5 - 0.36 * k) : T.thick * 0.5, 3, handLit(twig, 0.15));
    const nb = B.n(P.branches[0], P.branches[1]);
    let n = 0;
    for (let l = 0; !dry && P.among && l < B.n(P.among, 3); l++) {
      // Leaves among its lowest branches, smaller than the stem's.
      const q = handAlong(axis, 0.02 + 0.4 * l / P.among), f = handRing(q.dir, l * 2.39996 + 1, 1.05), len = long * (0.3 - 0.03 * l);
      handLeaf(B, q.at, f.t, f.n, { len: len, wid: len * T.blade.wide * B.n(0.9, 1.6), stalk: 0, peak: 0.4, foot: 0.3, tip: 1.5, rise: 0.2,
                                    droop: 0.5, fold: 0.3, shade: 0.85 + 0.2 * rnd(), rows: 4, cols: 2 });
    }
    for (let b = 0; b < nb; b++) {
      const t = (b + 0.5) / nb, q = handAlong(axis, t * 0.94), f = handRing(q.dir, b * 2.39996, (P.lean || 0.95) - 0.4 * t);
      const bl = long * (0.14 + 0.4 * Math.pow(1 - t, 0.8)) * (P.spread || 1);
      const bp = handPath(q.at, f.t, _hdUnit(_hdAdd(f.r, [0, -0.15, 0])), bl, B.n(4, 2), 1.2);
      handTube(B.pig, bp, T.thick * (P.gap ? 0.13 : 0.28), 3, handLit(twig, 0.15));
      if (!B.whole()) {
        // Far off a branch is one long knob of its colour.
        for (let i = 0; i < 2; i++) {
          head(B, handAlong(bp, 0.35 + 0.45 * i).at, [0, 1, 0], T.top.size, what(n++), dry, rnd, bl * 0.28);
        }
        continue;
      }
      const per = P.gap ? Math.max(4, Math.round(bl / P.gap)) : Math.max(3, Math.round(P.heads * bl / (long * 0.48 * (P.spread || 1))));
      for (let i = 0; i < per; i++) {
        const at = handAlong(bp, (i + 0.8) / (per + 0.3)), side = _hdCross(at.dir, [0, 1, 0]);
        // One side and the other by turns; or four abreast, scattered.
        const lane = ((i * 3) % 4) - 1.5;
        const p = P.gap ? _hdAdd(at.at, _hdAdd([0, T.top.size * (0.75 - 0.42 * Math.abs(lane)) * (0.6 + 0.8 * rnd()), 0], _hdMul(side, lane * T.top.size * (0.6 + 0.4 * rnd()))))
          : _hdAdd(at.at, _hdAdd([0, T.top.size * 0.7, 0], _hdMul(side, (i % 2 ? 1 : -1) * T.top.size * (0.6 + 0.5 * rnd()))));
        // A low branch's end opens last.
        const does = what(n++), late = what === STAGES.flower && (P.tips && t < 0.5 && i > per * 0.68 || t < P.down);
        const lean = P.gap ? lane * 0.6 + 0.5 * (rnd() - 0.5) : (rnd() - 0.5) * 0.8;
        head(B, p, _hdUnit(_hdAdd(T.star ? _hdAdd(at.dir, [0, 0.25, 0]) : [0, 1, 0], _hdMul(side, lean * (T.star ? 1.7 : 1)))), T.top.size * (0.85 + 0.3 * rnd()) * (late ? 0.8 : 1),
             late ? 'bud' : does, dry, rnd, 0);
      }
    }
  }

  // A yarrow's leaf: a feather, cut twice.
  function feather(B, at, dir, up, len, shade) {
    const side = _hdCross(up, dir), n = B.n(11, 4);
    handSheet(B.leaf, at, dir, up, { len: len, wid: len * 0.03, rows: B.n(3, 1), cols: 1, profile: () => 1, bend: [0.1, -0.5],
                                     uv: 'par', col: () => [shade * 0.9, shade * 0.93, shade * 0.82] });
    for (let j = 0; j < n; j++) {
      const x = 0.12 + 0.86 * (j / (n - 1)), l = len * 0.13 * Math.sin(Math.PI * Math.pow(x, 0.7)) + len * 0.02;
      const p = _hdAdd(at, _hdAdd(_hdMul(dir, len * x * Math.cos(0.3 * x)), _hdMul(up, -len * x * x * 0.2)));
      for (let s = -1; s <= 1; s += 2) {
        handSheet(B.leaf, p, _hdUnit(_hdAdd(_hdMul(side, s), _hdMul(dir, 0.55))), up, {
          len: l, wid: l * 0.55 * B.n(1, 1.6), rows: B.n(2, 1), cols: 1, profile: handOutline(0.45, 0.4, 1.2, 1),
          bend: [0.2, -0.3], uv: 'par', col: (u) => [shade * (0.9 + 0.1 * u), shade, shade * 0.88] });
      }
    }
  }

  // The tall showy yarrow's leaf: a comb. A strap, folded a little along its rib, and
  // off both its edges a row of close sharp teeth that point forward.
  function comb(B, at, dir, up, len, shade) {
    const L = B.leaf, wid = len * T.comb.wide * B.n(1, 1.5), n = B.n(T.comb.teeth, 4), side = _hdCross(up, dir), out = handOutline(0.45, 0.5, 0.55, 1);
    const way = (x, y) => { const a = 0.2 - 1.05 * x; return y ? _hdAdd(_hdMul(dir, -Math.sin(a)), _hdMul(up, Math.cos(a))) : _hdAdd(_hdMul(dir, Math.cos(a)), _hdMul(up, Math.sin(a))); };
    const tone = (v) => [shade * v * 0.97, shade * v, shade * v * 0.9], base = L.pos.length / 3;
    let c = at;
    // The rib has a corner to every second tooth: two teeth a side are seven triangles.
    let rib = 0, edge = 0;
    for (let i = 0; i <= n; i++) {
      const x = i / n, w = wid * 0.5 * Math.max(0.12, out(x)), nn = way(x, true), at0 = L.pos.length / 3, last = i === n;
      if (i) c = _hdAdd(c, _hdMul(way(x - 0.5 / n), len / n));
      for (const s of [-1, 1]) {
        _hdVert(L, _hdAdd(c, _hdAdd(_hdMul(side, s * w * 0.5), _hdMul(nn, w * 0.18))), tone(0.94), s * 0.5, x);
        // A tooth leaves the edge here and points on past the next.
        if (!last) _hdVert(L, _hdAdd(c, _hdAdd(_hdMul(side, s * w * (i % 2 ? 0.92 : 1)), _hdAdd(_hdMul(nn, w * 0.12), _hdMul(way(x), len / n * 1.15)))), tone(1.06), s, x);
      }
      const w2 = last ? 1 : 2;
      if (i) L.idx.push(edge, edge + 1, at0, edge + 2, at0 + w2, edge + 3);
      if (i % 2 === 0 || last) {
        const mid = L.pos.length / 3;
        _hdVert(L, last ? _hdAdd(c, _hdMul(way(x), len / n * 0.8)) : c, tone(1.14), 0, x);
        if (i) L.idx.push(rib, at0, mid, rib, mid, at0 + w2, rib, edge, at0, rib, at0 + w2, edge + 2);
        rib = mid;
      } else L.idx.push(rib, edge, at0, rib, at0 + w2, edge + 2);
      edge = at0;
    }
  }

  // The leaves of each kind up one stem, and at the ground.
  function leaves(B, pts, H, base, rnd) {
    const kind = T.head, shade = () => 0.8 + 0.25 * rnd();
    if (T.comb) {
      const Q = T.comb, most = Math.min(Q.most, H * Q.len);
      handLeaves(B, pts, { n: B.n(Q.n[0], Q.n[1]), from: 0.05, to: 0.9, lean: (k) => 1.15 - 0.3 * k,
                           draw: (b, at, d, up, k) => comb(b, at, d, up, most * (0.62 + 0.38 * Math.sin(Math.PI * Math.min(1, k + 0.2))) * (0.8 + 0.35 * rnd()), shade()) }, rnd);
      for (let i = 0; i < (base ? B.n(4, 2) : 0); i++) {
        const az = rnd() * 6.283, el = 0.6 + 0.5 * rnd();
        comb(B, pts[0], handDir(az, el), handDir(az, el + 1.571), most * (0.8 + 0.3 * rnd()), shade());
      }
    } else if (kind === 'yarrow') {
      handLeaves(B, pts, { n: B.n(12, 6), from: 0.06, to: 0.86, lean: (k) => 0.95 - 0.25 * k,
                           draw: (b, at, d, up, k) => feather(b, at, d, up, Math.min(0.11, H * 0.22) * (1 - 0.5 * k), shade()) }, rnd);
      for (let i = 0; i < (base ? B.n(4, 2) : 0); i++) {
        const az = rnd() * 6.283, el = 0.5 + 0.4 * rnd();
        feather(B, pts[0], handDir(az, el), handDir(az, el + 1.571), Math.min(0.13, H * 0.26), shade());
      }
    } else if (T.sparse) {
      // The prairie goldenrod: narrow and three-nerved, the longest on the
      // stem's lowest third and at the ground, few and small above.
      const one = (k) => {
        const l = Math.min(0.1, H * 0.17) * Math.pow(1 - 0.7 * k, 1.1) * (0.85 + 0.3 * rnd());
        return { len: l, wid: Math.max(0.0022, l * 0.1) * B.n(1, 1.8), stalk: 0, peak: 0.5, foot: 0.3, tip: 1.4, rise: 0.1,
                 droop: 0.3 + 0.3 * rnd(), fold: 0.35, veins: 'par', shade: shade(), rows: 4, cols: 1 };
      };
      handLeaves(B, pts, { n: B.n(8, 4), from: 0.04, to: 0.38, lean: 0.6, leaf: one }, rnd);
      handLeaves(B, pts, { n: B.n(6, 3), from: 0.46, to: 0.9, lean: 0.45, leaf: one }, rnd);
      for (let i = 0; i < (base ? B.n(5, 3) : 0); i++) {
        const az = rnd() * 6.283, el = 0.75 + 0.45 * rnd(), l = Math.min(0.14, H * 0.24) * (0.75 + 0.4 * rnd());
        handLeaf(B, [pts[0][0], 0.004, pts[0][2]], handDir(az, el), handDir(az, el + 1.571), {
          len: l, wid: l * 0.13 * B.n(1, 1.5), stalk: l * 0.25, peak: 0.55, foot: 0.25, tip: 1.3, droop: 0.5, fold: 0.35,
          veins: 'par', shade: shade(), rows: 5, cols: 2 });
      }
    } else if (T.plume || T.blade) {
      // The elegant goldenrod: lance leaves, toothed, crowded all the way up. The
      // late and the flat-topped one's, by their own numbers (`blade`).
      const Q = T.blade || { n: [26, 12], len: 0.12, most: 0.11, wide: 0.17, teeth: 5 };
      handLeaves(B, pts, { n: B.n(Q.n[0], Q.n[1]), from: 0.05, to: 0.97, lean: (k) => 1.05 - 0.3 * k, leaf: (k) => {
        const l = Math.min(Q.most, H * Q.len) * (0.55 + 0.45 * Math.sin(Math.PI * Math.min(1, 0.15 + k))) * (0.85 + 0.3 * rnd());
        return { len: l, wid: l * Q.wide * B.n(1, 1.7), stalk: 0, peak: 0.4, foot: 0.3, tip: 1.5, teeth: Q.teeth, rise: 0.15, veins: Q.par ? 'par' : undefined,
                 droop: 0.35 + 0.35 * rnd(), fold: 0.3, shade: shade(), rows: Q.rows || (Q.par ? 4 : 5), cols: Q.par ? 1 : 2 };
      } }, rnd);
      for (let i = 0; Q.spoons && base && i < B.n(Q.spoons[0], Q.spoons[1]); i++) {
        const az = rnd() * 6.283, el = 0.3 + 0.7 * rnd(), l = Math.min(Q.spoons[2], H * 0.2) * (0.75 + 0.4 * rnd());
        handLeaf(B, pts[0], handDir(az, el), handDir(az, el + 1.571), { len: l, wid: l * Q.spoons[3] * B.n(1, 1.4), stalk: l * 0.45, peak: 0.66, foot: 0.16, tip: 0.75, teeth: 4, droop: 0.4, fold: 0.3, shade: shade(), rows: 6, cols: 2 });
      }
    } else if (kind === 'goldenrod') {
      handLeaves(B, pts, { n: B.n(18, 9), from: 0.06, to: 0.86, lean: 0.62, leaf: (k) => {
        const l = Math.min(0.075, H * 0.075) * (1 - 0.55 * k);
        return { len: l, wid: l * 0.42 * B.n(1, 1.3), stalk: 0, peak: 0.45, foot: 0.45, tip: 0.9, rise: 0.15, droop: 0.15,
                 fold: 0.35, shade: shade(), rows: 4, cols: 2 };
      } }, rnd);
      for (let i = 0; i < (base ? B.n(3, 2) : 0); i++) {
        const az = rnd() * 6.283, el = 0.55 + 0.4 * rnd(), l = Math.min(0.14, H * 0.15);
        handLeaf(B, pts[0], handDir(az, el), handDir(az, el + 1.571), {
          len: l, wid: l * 0.36, stalk: l * 0.5, peak: 0.45, foot: 0.25, tip: 0.85, droop: 0.45, fold: 0.3, shade: shade(), rows: 5, cols: 2 });
      }
    } else if (kind === 'joepye') {
      handLeaves(B, pts, { n: B.n(7, 5), from: 0.14, to: 0.86, per: 4, turn: 0.785, lean: 1.05, leaf: (k) => {
        const l = Math.min(0.17, H * 0.115) * (0.65 + 0.35 * Math.sin(Math.PI * Math.min(1, k + 0.2)));
        return { len: l, wid: l * 0.27 * B.n(1, 1.3), stalk: l * 0.07, peak: 0.38, foot: 0.2, tip: 1.5, teeth: 9, rise: 0.15,
                 droop: 0.35 + 0.3 * rnd(), fold: 0.3, shade: shade(), rows: 6, cols: 2 };
      } }, rnd);
    } else {
      // Pussytoes: a few narrow leaves held to the stem.
      const Q = T.cauline || [5, 0.014, 0.0028];
      handLeaves(B, pts, { n: B.n(Q[0], 2), from: Q[3] ? 0.04 : 0.12, to: 0.8, lean: 0.5, leaf: (k) => ({
        len: Q[1] * (1 - (Q[3] || 0) * k), wid: Q[2] * (1 - (Q[3] || 0) * 0.6 * k) * B.n(1, 1.6), stalk: 0, peak: 0.4, foot: 0.6, tip: 1.2, droop: Q[3] ? 0.45 : 0.1, fold: 0.3, veins: Q[3] ? [9, 9] : 'par',
        shade: shade() * (Q[3] ? 1.2 : 1), rows: Q[3] ? 4 : 2, cols: 1 }) }, rnd);
    }
  }

  // The field pussytoes' leaf: a spoon, green above; beneath it a second
  // sheet, white and a little larger, is the wool of its under side, and shows
  // from above as a white edge.
  function spoon(B, at, dir, up, l, w, shade) {
    const C = colours(), felt = T.rosettes.felt, out = felt ? handOutline(0.7, 0.2, 0.6, 2.2) : handOutline(0.7, 0.16, 0.7, 1.3);
    const sp = (grow, col) => ({ len: l * grow, wid: w * grow * grow * grow, rows: B.n(felt || 5, 2), cols: B.n(2, 1), profile: out, bend: [0.1, -0.3],
                                 cup: 0.35, uv: felt ? [9, 9] : 'leaf', col: col });              // (9: no vein is drawn on it)
    handSheet(B.leaf, at, dir, up, sp(1, (x) => { const v = shade * (0.9 + 0.12 * x); return [v * 0.97, v, v * 0.9]; }));
    if (B.whole()) handSheet(B.pig, _hdSub(at, _hdMul(up, 0.0004)), dir, up, sp(felt ? 1.012 : 1.028, () => handLit(C.under, 0.3)));
  }
  // Its rosettes, set out over the plant; each but the first at the end of a
  // runner from the nearest older one. Returns where they stand.
  function rosettes(B, o, rnd) {
    const W = o.W, R = T.rosettes, C = colours(), n = B.n(R.n[o.v ? 1 : 0], R.n[2]), at = [];
    for (let i = 0; i < n; i++) {
      const az = i * 2.39996 + rnd(), rr = W * 0.4 * Math.sqrt((i + 0.5) / n), c = [Math.cos(az) * rr, 0.008, Math.sin(az) * rr];
      let from = null, bd = Infinity;
      for (const q of at) { const d = _hdLen(_hdSub(q, c)); if (d < bd) { bd = d; from = q; } }
      if (from && bd > 0.02) {
        const mid = _hdLerp(from, c, 0.5);
        handTube(B.pig, [[from[0], 0.011, from[2]], [mid[0], 0.016, mid[2]], [c[0], 0.011, c[2]]], R.felt ? 0.0004 : 0.0006, 3, handLit(C.runner, 0.2));
      }
      at.push(c);
      for (let j = 0; j < B.n(R.per[0], R.per[1]); j++) {
        // The two youngest stand in the middle, half grown; or, `felt`, each a little lower and longer than the last.
        const a = j * 2.39996 + i, young = R.felt ? Math.pow(1 - j / R.per[0], 1.5) : j < 2 ? 1 : 0;
        const el = (R.felt ? 0.12 + 0.95 * young : young ? 0.75 : 0.2) + 0.35 * rnd(), l = Math.min(R.leaf[0], W * R.leaf[1]) * (0.65 + 0.5 * rnd()) * (R.felt ? 1.05 - 0.6 * young : young ? 0.55 : 1);
        spoon(B, c, handDir(a, el), handDir(a, el + 1.571), l, l * R.wide * B.n(1, 1.4), 0.75 + 0.25 * rnd());
      }
    }
    return at;
  }

  // The showy pussytoes' leaves, a tuft of long lances here and there, standing and
  // arching over; `gone`, its leaves are dead and only where they stood is wanted.
  function tufts(B, o, gone, rnd) {
    const R = T.tufts, n = B.n(R.n[o.v ? 1 : 0], R.n[2]), at = [];
    for (let i = 0; i < n; i++) {
      const az = i * 2.39996 + rnd(), rr = o.W * 0.36 * Math.sqrt((i + 0.5) / n), c = [Math.cos(az) * rr, 0, Math.sin(az) * rr];
      at.push(c);
      for (let j = 0; !gone && j < B.n(R.per[0], R.per[1]); j++) {
        const a = j * 2.39996 + i, el = 0.75 + 0.6 * rnd(), l = Math.min(R.leaf[0], o.H * R.leaf[1]) * (0.6 + 0.5 * rnd());
        handLeaf(B, c, handDir(a, el), handDir(a, el + 1.571), { len: l, wid: l * R.wide * B.n(1, 1.5), stalk: 0, peak: 0.6, foot: 0.22, tip: 1, rise: 0.15,
                                                                 droop: 0.45 + 1.1 * rnd(), fold: 0.4, veins: [9, 9], shade: 0.85 + 0.25 * rnd(), rows: 7, cols: 2 });
      }
    }
    return at;
  }

  // What the heads of a top are doing, by stage: the head's number in.
  const STAGES = {
    leaf:   null,
    budded: () => 'bud',
    flower: (i) => (i % 6 === 0 ? 'bud' : 'open'),
    late:   (i) => (i % 5 < 2 ? 'spent' : 'open'),
    seed:   () => 'seed',
    dry:    () => 'seed',
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const what = STAGES[st], dry = st === 'dry', mat = T.head === 'pussytoes';
    let feet = null;
    V = o.v;
    if (mat && T.rosettes) feet = rosettes(B, o, rnd);
    else if (T.tufts) feet = tufts(B, o, dry, rnd);
    else if (mat) {
      // The mat: small rosettes of spoon leaves, held just off the ground.
      const M = T.mat || { n: [30, 14], per: [9, 5], leaf: [0.028, 0.085], wide: 0.46, rows: 5 }, n = B.n(M.n[0], M.n[1]);
      for (let i = 0; i < n; i++) {
        const az = i * 2.39996 + rnd(), rr = W * 0.42 * Math.sqrt((i + 0.5) / n);
        const c = [Math.cos(az) * rr, 0.007, Math.sin(az) * rr];
        for (let j = 0; j < B.n(M.per[0], M.per[1]); j++) {
          const a = j * 2.39996 + i, el = (M.el || 0.3) + 0.45 * rnd(), l = Math.min(M.leaf[0], W * M.leaf[1]) * (0.7 + 0.5 * rnd());
          handLeaf(B, c, handDir(a, el), handDir(a, el + 1.571), {
            len: l, wid: l * M.wide * B.n(1, 1.5), stalk: 0, peak: 0.68, foot: 0.25, tip: 0.6, droop: 0.3, fold: 0.3,
            shade: 0.72 + 0.25 * rnd(), rows: M.rows, cols: 2 });
        }
      }
    }
    if (mat && !what) return;
    const stems = B.n(o.v ? T.stems[1] : T.stems[0], T.stems[2]);
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + rnd() * 0.6, out = Math.sqrt((i + 0.5) / stems);
      // A field pussytoes' stem stands in the middle of one of its rosettes.
      const c0 = feet ? [feet[i % feet.length][0], 0, feet[i % feet.length][2]] : [Math.cos(az) * W * T.out * out, 0, Math.sin(az) * W * T.out * out];
      const d0 = handDir(az, 1.571 - 0.04 - T.lean * out);
      const len = H * (mat ? 0.55 + 0.4 * rnd() : T.plume ? (T.plume.stand || 0.66) + 0.14 * rnd() : 0.8 + 0.17 * rnd()) - T.top.rad * 0.6;
      const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.7)), Math.max(0.03, len), B.n(7, 3), 1);
      handTube(B.pig, pts, (k) => T.thick * (1 - 0.45 * k), B.n(5, 3), (k) => {
        const c = dry ? C.dry : C.stem, v = 0.68 + 0.32 * Math.min(1, k * 4);
        return [c[0] * v, c[1] * v, c[2] * v, 0.12];
      });
      if (B.whole() && !dry && (mat || T.head === 'yarrow') && !T.face) {
        // Wool on the stem: a fringe down one side of it, or (`locks`, V4.80) short white
        // locks lying up it all round, so that it is pale at both its edges from anywhere.
        const at0 = rnd();
        if (!T.locks) handFringe(B.fuzz, pts, _hdPerp(handAlong(pts, 0.5).dir), T.thick * 2.2, handLit(C.wool, 0.9), handRun(HAND_COAT, 0.5, at0), 0.2);
        for (let j = 0; j < (T.locks || 0); j++) {
          const k = (j + (j * 0.618 + at0) % 1) / T.locks, q = handAlong(pts, k), f = handRing(q.dir, j * 2.39996 + i, 0.02 + 0.08 * ((j * 0.755) % 1)), r = T.thick * (1 - 0.45 * k);
          handSliver(B.pig, _hdAdd(q.at, _hdMul(f.r, r * 0.9)), f.t, _hdCross(f.t, f.n), r * (5 + 6 * ((j * 0.57) % 1)), r * 0.75, 0, handLit(handMix(C.stem, C.wool, 0.15), 0.3), handLit(C.wool, 0.6));
        }
      }
      if (!dry) leaves(B, pts, H, i < 3, rnd);
      else if (T.holds) handLeaves(B, pts, { n: B.n(T.holds, 6), from: 0.3, to: 0.96, lean: 2.1, draw: (b, at, d, up) => {
        const v = 1.1 + 0.6 * rnd(), curl = 2.6 * (rnd() - 0.5), c = handLit(_hdMul(C.dry, v), 0.3);
        handSheet(b.pig, at, d, up, { len: H * 0.05 * (0.6 + 0.6 * rnd()), wid: H * 0.0065, rows: 4, cols: 1, profile: handOutline(0.4, 0.4, 1.3, 1), bend: [0.4, curl], cup: 1.2, twist: (x) => 1.7 * curl * x, col: () => c });
      } }, rnd);
      if (!what && T.blade) {
        // Still growing: its youngest leaves close about its tip.
        handLeaves(B, pts, { n: B.n(9, 3), from: 0.95, to: 1, lean: (k) => 0.75 - 9 * (k - 0.95), leaf: () => {
          const l = Math.min(T.blade.most, H * T.blade.len) * (0.45 + 0.3 * rnd());
          return { len: l, wid: l * T.blade.wide * B.n(1, 1.7), stalk: 0, peak: 0.4, foot: 0.4, tip: 1.5, veins: T.blade.par ? 'par' : undefined,
                   rise: 0.1, droop: 0.35, fold: 0.4, shade: 0.95 + 0.15 * rnd(), rows: 4, cols: T.blade.par ? 1 : 2 };
        } }, rnd);
      }
      if (!what) continue;
      if (T.plume) { plume(B, pts, what, dry, rnd); continue; }
      top(B, pts, 1, what, dry, rnd);
      // The flat-topped goldenrod: leafy branches from its upper part, each
      // rising to the stem's own level and ending in its own top.
      for (let s = 0; T.sides && s < B.n(T.sides.n[0], T.sides.n[1]); s++) {
        const Q = T.sides, many = B.n(Q.n[0], Q.n[1]), k = Q.from + (Q.to - Q.from) * s / many, q = handAlong(pts, k);
        const off = Q.even ? Q.lean * (1 - Q.from) / (1 - k) : Q.lean, f = handRing(q.dir, s * 2.39996 + i, off + 0.15 * rnd());
        const sp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.75)), len * (1 - k) * (0.98 + 0.12 * rnd()) / (Q.even ? Math.cos(0.6 * off) : 1), B.n(4, 2), 1);
        handTube(B.pig, sp, T.thick * (Q.thick || 0.5), B.n(4, 3), handLit(dry ? C.dry : C.stem, 0.12));
        if (!dry && T.comb) {
          handLeaves(B, sp, { n: B.n(Q.leaves[0], Q.leaves[1]), from: 0.1, to: 0.5, lean: 0.7,
                              draw: (b, at, d, up) => comb(b, at, d, up, H * T.comb.len * 0.42 * (0.8 + 0.4 * rnd()), 0.85 + 0.25 * rnd()) }, rnd);
        } else if (!dry) {
          handLeaves(B, sp, { n: B.n(Q.leaves[0], Q.leaves[1]), from: 0.08, to: 0.86, lean: 0.8, leaf: () => {
            const l = Math.min(T.blade.most, H * T.blade.len) * 0.62 * (0.75 + 0.4 * rnd());
            return { len: l, wid: l * T.blade.wide * B.n(1.05, 1.8), stalk: 0, peak: 0.4, foot: 0.4, tip: 1.4, rise: 0.15, droop: 0.3, fold: 0.3,
                     veins: 'par', shade: 0.85 + 0.25 * rnd(), rows: 3, cols: 1 };
          } }, rnd);
        }
        top(B, sp, Q.scale * (0.85 + 0.2 * rnd()), s < Q.later && what === STAGES.flower ? STAGES.budded : what, dry, rnd);
      }
      // Joe-Pye weed: two smaller tops beside the first, from the last whorl.
      for (let s = 0; s < (T.head === 'joepye' ? 2 : 0); s++) {
        const q = handAlong(pts, 0.86), f = handRing(q.dir, s * 3.1416 + i, 0.55);
        const sp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.6)), len * 0.13, B.n(3, 2), 1);
        handTube(B.pig, sp, T.thick * 0.5, B.n(4, 3), handLit(dry ? C.dry : C.stem, 0.12));
        top(B, sp, 0.55, what, dry, rnd);
      }
    }
    if (T.shoots && !dry) shoots(B, o, rnd);
  }

  // Short leafy shoots about the foot of the stems, none of them to flower.
  function shoots(B, o, rnd) {
    for (let i = 0; i < B.n(T.shoots[0], T.shoots[1]); i++) {
      const az = i * 2.39996 + 1.2, r = o.W * (0.1 + 0.2 * rnd()), d = handDir(az, 1.25), pts = handPath([Math.cos(az) * r, 0, Math.sin(az) * r], d, [0, 1, 0], o.H * (0.13 + 0.16 * rnd()), B.n(3, 1), 1);
      handTube(B.pig, pts, T.thick * 0.6, 3, handLit(colours().stem, 0.12));
      handLeaves(B, pts, { n: B.n(9, 4), from: 0.12, to: 1, lean: (k) => 1.25 - 0.8 * k,
                           draw: (b, at, dir, up, k) => comb(b, at, dir, up, o.H * T.comb.len * (0.95 - 0.35 * k) * (0.8 + 0.3 * rnd()), 0.85 + 0.25 * rnd()) }, rnd);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 7, p.bloom_end || 8);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.75) return 'flower';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, stage: stage,
      card: KINDS[key].sexes ? { each: true } : null,      // from a distance too, a male is a male (15ia-handcards.js)
      under: KINDS[key].under, skin: KINDS[key].skin,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      // The tall ones come up with the spring; a mat is at the ground all year.
      rises: KINDS[key].head === 'pussytoes' && !KINDS[key].tufts ? {} : { leaf: true, budded: true },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The asters, made by hand: smooth (V4.48), Lindley's (V4.49), swamp
//    (V4.52), greater northern and showy (V4.58), many-flowered (V4.74), two
//    fleabanes and six asters of wet and dry ground (V4.80), F369 ─────────────
//
// *Symphyotrichum laeve*. The owner, on the reference page, 21 December 2026:
// *"The centre ought to be smaller relative to the petals. The part of the
// plant that was the bud, that sits below the flower, is distinct and should
// be represented. Some of the flowers leave a little room metween the petals
// where as the current graphic looks more dense. The center often has a
// little purple/red element in addition to the yellow."* The owner's notes on
// Lindley's, the Showy and the Greater Northern aster ask for the same head
// (rays that are oblong ovals, not triangles, and do not touch), so this is
// the one the others will be made from.
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the head** (24796260, 90163268, 24563179, 580863129): about twenty
//     rays, each a narrow strap a centimetre long with a blunt end, lavender
//     blue, a little unevenly spaced so the green shows between them, some
//     turned on their edge; a small disc, yellow where its florets have just
//     opened and red-purple where they are older;
//   * **what sits under it** (246600934, the side view): a bell of small
//     bracts lying over one another in rows, pale with a green diamond at
//     each tip. Shut, it is the bud;
//   * **the plant** (174402823, 49456819): a few upright stems, bare and
//     often red below, branching in their upper half into an open spray, a
//     head at each tip; leaves thick, smooth and blue-green, lance-shaped
//     with no teeth, clasping the stem, smaller upward until they are scales
//     on the branches (24309025, 202264901);
//   * **in seed** (324516676): the rays gone, each head a small tan brush.
//
// **Lindley's aster** (*S. ciliolatum*, V4.49) is the same head with its own
// numbers (KINDS). The owner: *"The petals are more sparse/do not touch. They
// are oblong ovals rather than triangular. The centre is sometimes yellow,
// sometimes red and sometimes a mix of the 2. Ian Whyte's photo shows this.
// The leaves have pointed tips rather than being totally round."* From its
// picks (352541696, 439281619, 229411227): a dozen to eighteen pale
// lavender-blue rays with air between them, most discs already rose-red, on
// a few leaning red-brown stems; and its leaves (434654074, 535664799):
// heart-shaped and pointed at the ground, toothed, on winged stalks.
//
// **The greater northern aster** (*Canadanthus modestus*, V4.58). The owner:
// *"The flower petals should be oblong ovals not triangles. They are curl in
// at the tip of the petal, slightly. "* From its picks:
//
//   * **the head** (303751898, 106668651, 310817099): three and a half
//     centimetres across; thirty to forty narrow violet rays, each a strap as
//     wide at three quarters of its length as at one quarter and blunt at the
//     end (`strap`), its last quarter curling up and in (`curl`); a wide disc,
//     cream and tan, going red-brown; under it a shaggy bell of narrow purple
//     bracts that stand off it (`shag`), so a bud is a purple bristle;
//   * **the plant** (545598801, 428325948, 307182391): leafy purple-red stems,
//     unbranched below; lance leaves a hand long, clasping, with a few small
//     teeth, all the way up and along the branches; the upper half a
//     flat-topped spray, every branch reaching the top (`flat`), a dozen
//     heads to a stem.
//
// **The showy aster** (*Eurybia conspicua*, V4.58). The owner: *"Leaves are a
// bit longer and less wide than the graphic shows. Flowers petals are long
// oblong ovals not trianlges and petals appear a bit more sparse than solidly
// filled."* From its picks:
//
//   * **the head** (407471108, 415571289): thirteen to eighteen long lilac
//     straps with as much air as ray between them, blunt at the end and
//     hanging a little; a yellow disc; a broad pale bell, green at the bracts'
//     tips;
//   * **the leaf** (290068289, 580652724, 446314831): large and firm, twelve
//     centimetres by four and a half (two and a half times as long as wide,
//     where the drawing before was rounder), widest near the middle, sharply
//     toothed, on a short winged stalk; a few up each stiff stem, smaller
//     upward, and a rosette of them at the ground;
//   * **the plant** (446314831, 148727974): a few stiff stems, and at the
//     very top a small flat-topped spray.
//
// **The many-flowered aster** (*Symphyotrichum ericoides*, V4.74), in 73% of
// the plans, is the family's other habit: not a few large heads but hundreds a
// centimetre across, along wands. From its photographs (none is the owner's
// pick; the owner has not reviewed it):
//
//   * **the head** (465858231, 157957733): twelve to seventeen short white
//     rays with blunt ends round a small yellow disc that goes red-brown, on a
//     green cup whose bracts' tips stand off it;
//   * **the wand** (`wand`; 465858231, 10707257): a branch's last half set with
//     heads on short stalks, most of them turned to its upper side and pressed
//     so close they touch;
//   * **the plant** (10707257, 165155292, 492472745): many wiry stems, brown
//     and bare at the foot, branched from a third of the way up into a bush, every
//     stem and branch crowded with stiff leaves a centimetre or two long and two
//     millimetres wide;
//   * **in seed** (276230362): the wands still there, brown, each head a small
//     tan tuft.
//
// **The smooth fleabane** (*Erigeron glabellus*, V4.80). The owner: *"The
// leaves are skinnier and longer."* A fleabane is not an aster with more rays:
// its bracts are one row in a shallow bowl, its disc wide and low, its rays in
// two layers (`fringe`, `fringed`). From its picks:
//
//   * **the head** (211257396, 416103645): three and a half centimetres across;
//     seventy-two rays can be counted and perhaps ninety are there, pressed
//     side by side, each a strap seven times as long as wide with a blunt end,
//     lilac-pink and deeper at the tip (nearer white in 702341840, and a white
//     plant is on file, 609845222); the disc two fifths of the head, orange in
//     its middle where it is shut, gold where it is open, and a pale ring
//     leaning out over the rays' feet. Its buds are round and shaggy, pink-white
//     (702341840); spent, the rays shrivel and hang on (43382823);
//   * **the leaf** (561234277, 543110961): at the ground a strap seven to nine
//     centimetres long and four to five and a half times that of its width,
//     widest at two thirds, round-ended, untoothed, with a pale midrib and a long narrow
//     stalk; forty and more in a patch as wide as two hands. Few and narrow up
//     the stem;
//   * **the plant** (702341840): stems green, thin and curving up from the
//     patch, each to its own height, with one head, two or three; near thirty open
//     in one clump, each looking its own way.
//
// **The Philadelphia fleabane** (*Erigeron philadelphicus*, V4.80; the owner
// ticked its leaves, habit, count, centre and cluster). From its picks:
//
//   * **the head** (208129799, 13932517): two centimetres across; ninety rays
//     can be told apart and about a hundred and fifty are there, each fourteen times
//     as long as wide, white at the foot and lilac-pink at the tip, some bent;
//     the disc two fifths of it, bright yellow. From behind (398631871) a
//     shallow green bowl of narrow bracts, on a stalk a quarter as thick. The
//     shut buds hang, round and green (13932517), and turn up as pink brushes; spent,
//     the rays are cream threads curled every way (129144907);
//   * **the top** (13932517, 282616518, 43771800): forked in its last quarter into a
//     loose bunch, eight to nineteen heads open at once and as many buds;
//   * **the leaves**: at the ground one rosette as wide as a dinner plate, of
//     sixteen to twenty-five straps three to four times as long as wide, scalloped in their
//     outer half (497576302, 632043562, 36369312); up the stem a few, two and
//     a half times as long as wide, whose two round lobes clasp it (33928475).
//
// **The Arctic aster** (*Eurybia sibirica*, V4.80), from what is on file for it:
//
//   * **the head** (419252680, 113321526): three and a half centimetres across, a
//     third of it disc; nineteen pale lilac straps, five times as long as wide,
//     with air between them. The disc opens gold round a shut brown-green middle,
//     goes maroon between the gold, and ends a raspberry ball with cream lips and
//     half its rays gone (`crown`); narrow purple-tipped bracts stand off it;
//   * **the plant** (521125477, 113321526): a low leafy patch, its stems dark red
//     and leaning out, one head to three on long bare stalks above the leaves, and
//     leafy shoots with none; lances seven centimetres long, a quarter as wide,
//     widest past the middle and dark green to the stalks' foot.
//
// **The flat-topped white aster** (*Doellingeria umbellata*, V4.80), from what is
// on file for it:
//
//   * **the head** (543103738, 559594921, 238556925): two centimetres across, seven
//     to ten white oblongs, a third as wide as long, unevenly round a disc of bright
//     yellow bristles that goes cream and then tan, and swells to a knobbed ball
//     (154426721); a green cup as deep as it is wide, and a band of white hairs over it;
//   * **the plant** (54540667, 585650669, 545010656): stout stems, unbranched until
//     their last sixth, set to the top with leaves a hand long, a quarter as wide and
//     pointed at both ends; over them one level plate of heads (154426721), and
//     smaller ones on branches under it. In autumn the leaves go crimson while it
//     still flowers (223742818), its heads small brown-white brushes (54540667).
//
// **The marsh aster** (*Symphyotrichum boreale*, V4.80), from what is on file for it:
//
//   * **the head** (409611309, 4650200, 172609838): two centimetres and a bit
//     across, two dozen to thirty white straps six times as long as wide, a disc
//     a quarter of it, gold and then rust; the cup deeper than most, its bracts
//     green, narrow and standing off;
//   * **the plant** (10659882, 554185954, 4650200): slender dark purple stems, each
//     alone, wiry branches in their top third with four heads to sixteen; leaves
//     seven to ten centimetres long and four millimetres wide, held up (172609839).
//
// **The white prairie aster** (*Symphyotrichum falcatum*, V4.80), from what is on
// file for it:
//
//   * **the head** (443038511, 563741278): under two centimetres across, thirteen to
//     eighteen white oblongs a quarter as wide as long, the disc yellow and then rust;
//     spent, its rays roll into short white scrolls round tan knobs;
//   * **the plant** (411221514, 317141313, 437084918): low stems leaning out of a patch,
//     each with a column of twenty and more heads round its last hand's breadth, or
//     bunches of three to five on short side branches; stiff grey-green leaves one
//     to three centimetres long, close together to the foot (443038511).
//
// **The willow asters** (V4.80), from what is on file for them; one photograph,
// 219388925, is on file for both, and gives both the leafy branch:
//
//   * **the western** (*Symphyotrichum hesperium*): heads two and a half centimetres
//     across, twenty to twenty-eight lilac-blue rays drawn out to a point round a disc
//     yellow in the middle and maroon at its edge (299944252, 92305575); buds pink
//     brushes in a star of small leaves, lances ten centimetres long (219388925);
//   * **the willow aster** (*S. lanceolatum*): white, under two centimetres, two dozen
//     rays and more, the disc yellow and then wine-red (184353707), one above another
//     up long leafy sprays (578128469, 74174808); smooth dark lances (409501503);
//     each head in seed a ball of cream-white down, thirty in a hand (441870374).
//
// **The leafy aster** (*Symphyotrichum foliaceum*, V5.15, F501), of the mountain walk: a head
// three and a half centimetres across, some three dozen pale lavender rays, blunt, round a
// yellow disc (99232928); under it eight to ten bracts that are leaves, a centimetre long
// and standing off it (`shag`'s own numbers: 413336398, 2177980); spent, the rays curl to
// violet scrolls (2177979); stem leaves broad oblongs with no stalk, half round the stem at
// their foot (2177979); a few stems, one to a few heads each (413336398). Estimated: its
// stems (six), leaves at the ground, seed and winter.
//
// **Through the year**, from the months recorded for it (flowering August to
// October): leafy stems; green buds in July; the first heads; full flower in
// September; in October heads still open among the brushes; brown stems
// holding the brushes in the snow. The two of V4.58 flower July to September
// and go through the same year a month earlier.
//
// Estimates, stated (P9): the stems of a grown plant (six), the heads a stem
// carries (about nine), the rays of a head (16 to 22; the flora says 15 to
// 30), and every colour here, read off the photographs by eye and by the
// owner's clicks. For the two of V4.58: the greater northern aster's stems
// (five), leaves to a stem (thirty: the catalogue has twenty joints) and
// heads to a stem (thirteen), the showy aster's stems (four), leaves to a
// stem (seven: the catalogue has six joints) and heads to a stem (eleven),
// and their colours the same way. For the many-flowered: its stems (a dozen;
// the catalogue's 48 are its flowering branches, of which there are seventy
// here), the heads of a wand (about twenty-five, nineteen hundred to a plant), and
// its colours. A head this small is drawn in thirty triangles: its rays are
// flat slivers and its disc one star (`tinyHead`, `handStar`). For the two
// fleabanes: their stems (sixteen, and three), their seeding buttons (one
// blurred photograph shows them, 43771800) and their colours; most of their
// triangles are rays and florets, some thousand to a head. The Arctic aster's: its
// stems (twenty-eight, ten of them leaves only: the catalogue has eight in flower,
// and the photographs a patch) and its faint teeth left out. The flat-topped white
// aster's: its heads to a stem (sixty; the photographs show a hundred) and that the whole
// plant is crimson in the last month it flowers. The marsh aster's: its stems (thirteen;
// the catalogue has twelve in flower). The white prairie aster's: its stems (eleven; the
// catalogue has sixteen in flower). The willow asters': their stems (eight) and heads to
// a stem (about thirty); no photograph shows a whole western willow aster, so its
// numbers are its kin's. And the colours of all eight, read off by eye. Their triangles
// go to their heads: four fifths and more of them, two thirds in the willow asters, and
// in the Arctic aster a little over half, its leaves taking a third.

(function () {
  // What differs between the asters made so far, each read off its own
  // photographs: the rays' colours (inside at foot and tip, and beneath), how
  // many (`rays`: at least, and how many more), how long (`reach`, in bell
  // radii) and how broad; how old a disc is before it has gone red (`old`: the
  // lower, the more red discs); the stems (whole plant, its other variant,
  // light), how far they stand apart and lean; a head's bell (m); the stem
  // leaves; leaves at the ground; the branches of the spray; how red the stems
  // stay; the green.
  const KINDS = {
    'symphyotrichum laeve': {
      ray0: '#ab96ea', ray1: '#7b63d4', rayB: '#a291de', rays: [16, 7], reach: [2.9, 0.8], broad: 0.6, old: 0.55,
      stems: [7, 6, 4], out: 0.2, lean: 0.1, head: 0.0037, leaves: [26, 12],
      leaf: { len: 0.115, most: 0.12, wide: 0.25, foot: 0.5, stalk: 0, teeth: 0, fade: 0.5 },
      basal: 0, branches: [6, 3], red: 0, green: '#6f9068' },
    // Lindley's: paler, fewer and longer rays; most discs gone rose; a few
    // leaning red stems; toothed leaves on winged stalks, heart-shaped and
    // pointed at the ground (434654074, 535664799).
    'symphyotrichum ciliolatum': {
      ray0: '#c7c8f3', ray1: '#9d9de4', rayB: '#b9baea', rays: [12, 6], reach: [3.3, 1.0], broad: 0.5, old: 0.3,
      stems: [4, 3, 3], out: 0.14, lean: 0.14, head: 0.0038, leaves: [14, 8],
      leaf: { len: 0.15, most: 0.125, wide: 0.44, foot: 0.3, stalk: 0.28, teeth: 6, fade: 0.55 },
      basal: 7, branches: [7, 4], red: 0.4, green: '#659443' },
    // The swamp aster (V4.52): tall, on a few stout purple stems (`thick`,
    // `stem0`); thirty to forty narrow rays, blue-violet, round a yellow disc;
    // long lance leaves with no stalk, broad where they clasp the stem, all
    // the way up it and along its branches (`leafy`: 160511919, 413960090; the
    // flower 160701207, 236832779). `lite`: a head of so many rays is drawn
    // with fewer steps along each and fewer florets.
    'symphyotrichum puniceum': {
      ray0: '#9297db', ray1: '#7e84cf', rayB: '#8e93d6', rays: [30, 12], reach: [3.3, 0.7], broad: 0.36, old: 0.8,
      stems: [5, 4, 3], out: 0.16, lean: 0.15, head: 0.0043, leaves: [40, 14],
      leaf: { len: 0.105, most: 0.19, wide: 0.22, foot: 0.8, stalk: 0, teeth: 0, fade: 0.5 },
      basal: 0, branches: [9, 6], red: 0.6, green: '#5f9a4e', thick: 2.2, stem0: '#8a3560', lite: true, leafy: true },
    // The greater northern aster (V4.58): many narrow rays that are straps to
    // their blunt ends (`strap`) and curl up and in at the tip (`curl`,
    // radians); a wide disc (`eye`, of the others') in its own colours; a
    // shaggy purple bell (`shag`, `cup0`, `cup1`); leafy to the top, its spray
    // from half way up (`from`: where the branches start, and how far up they
    // go on), every branch reaching the top so the heads stand at one level
    // (`flat`), one or two heads beside each branch's own (`side`).
    'canadanthus modestus': {
      ray0: '#b9a0f2', ray1: '#8c6ace', rayB: '#a590e2', rays: [30, 12], reach: [3.2, 0.7], broad: 0.34, old: 0.5,
      stems: [5, 4, 3], out: 0.3, lean: 0.2, head: 0.005, leaves: [30, 10],
      leaf: { len: 0.12, most: 0.13, wide: 0.24, foot: 0.7, stalk: 0, teeth: 3, fade: 0.45 },
      basal: 0, branches: [4, 3], red: 0.5, green: '#4f8a2e', thick: 1.7, stem0: '#7a3b55', leafy: true, side: 2,
      strap: true, curl: 0.9, eye: 1.5, disc: ['#e0cf8a', '#8a4038', '#a98a4a'], shag: true, cup0: '#9aa37a', cup1: '#6a4a6a',
      flat: true, from: [0.55, 0.35] },
    // The showy aster (V4.58): few rays, long, with air between them, hanging
    // a little (`droop`); big toothed leaves widest near the middle (`peak`),
    // a few to a stiff stem and a rosette at the ground (`ground`: a ground
    // leaf's length in metres and of the height, breadth, stalk and outline);
    // a small spray at the very top.
    'eurybia conspicua': {
      ray0: '#c4aaec', ray1: '#a383dc', rayB: '#b69fe2', rays: [13, 6], reach: [3.3, 0.9], broad: 0.5, old: 0.7,
      stems: [4, 3, 2], out: 0.2, lean: 0.12, head: 0.0045, leaves: [7, 5],
      leaf: { len: 0.2, most: 0.13, wide: 0.4, foot: 0.3, stalk: 0.1, teeth: 7, fade: 0.55, peak: 0.45, droop: 0.1 },
      basal: 6, ground: { most: 0.13, len: 0.2, wide: 0.4, stalk: 0.22, peak: 0.45, foot: 0.25 },
      branches: [5, 3], red: 0.3, green: '#5f8a4c', thick: 1.8, side: 1, strap: true, droop: 0.55, eye: 1.2,
      cup0: '#cfd8b0', cup1: '#5f8a44', flat: true, from: [0.72, 0.2] },
    // The many-flowered aster (V4.74): heads a centimetre across, built small
    // (`tiny`), set along the ends of leafy wands (`wand`: the heads of one,
    // whole and light, the share of it that is bare of them, its longest as a
    // share of the stem, its leaves and their length in metres, and a head's
    // stalk by the head's own radius). `mix`: its own share of heads in bud,
    // open, spent and in seed where STAGES' is not its: it has two months to
    // flower in, so August is already the height of it.
    'symphyotrichum ericoides': {
      ray0: '#fbfbf7', ray1: '#ffffff', rayB: '#eceae2', rays: [12, 6], reach: [2.5, 0.6], broad: 0.84, old: 0.62,
      stems: [11, 10, 5], out: 0.24, lean: 0.3, head: 0.0021, leaves: [90, 12],
      leaf: { len: 0.034, most: 0.027, wide: 0.17, foot: 0.7, stalk: 0, teeth: 0, fade: 0.3, droop: 0.05 },
      basal: 0, branches: [6, 3], red: 0.55, green: '#7d9757', thick: 0.48, stem0: '#6d4c3a',
      disc: ['#ecc23a', '#a4532f', '#b98a26'], cup0: '#b9c98c', cup1: '#5d7f3c', tiny: true,
      wand: { heads: [28, 3], bare: 0.56, long: 0.32, from: 0.3, leaves: [36, 4], leaf: 0.0165, stalk: [2, 6.5] },
      mix: { flower: [0.2, 0.76, 0.04, 0] } },
    // The smooth fleabane (V4.80): no aster's head but a fleabane's (`fringe`):
    // `rays` twice as many, `florets` how many show on the disc, `rows` the
    // steps along a ray, `round` a round end to each (broad ones alone: the next
    // kind's are threads), `brush` the share of its buds that have begun to open,
    // `show` how far its rays colour the top of a shut one, `pale` how far they
    // have faded when they are spent.
    // Its stems curve up out of one tuft (`lean`), each to its own height
    // (`vary`: the least, and how much more, of the plant's), with no branch, one
    // to three (`few`; `fork`: how far off it they stand, radians), and every
    // head looks its own way (`tilt`). Until
    // it buds it is its leaves alone (`bolts`): straps at the ground
    // (`ground.strap`), from several crowns, their stalk narrow so far out (`base`).
    'erigeron glabellus': {
      ray0: '#bc99e0', ray1: '#9d76cc', rayB: '#ac8bd6', rays: [76, 14], reach: [1.36, 0.38], broad: 0.22, old: 0.9, eye: 1.1,
      stems: [16, 15, 5], out: 0.22, lean: 0.32, head: 0.0066, leaves: [8, 3], vary: [0.58, 0.4],
      leaf: { len: 0.17, most: 0.08, wide: 0.15, foot: 0.62, stalk: 0, teeth: 0, fade: 0.6, peak: 0.42, droop: 0.1 },
      basal: 60, ground: { strap: true, crowns: 10, most: 0.115, len: 0.25, wide: 0.195, peak: 0.66, foot: 0.13, base: 1.5, tip: 0.5, teeth: 0 },
      branches: [3, 1], few: true, fork: 0.42, side: 0, red: 0, green: '#5a8c42', thick: 0.72, stem0: '#7e9552',
      disc: ['#ffcb00', '#8d7a34', '#b87002'], cup0: '#b9c48a', cup1: '#6c8a44',
      flat: true, from: [0.5, 0.36], tilt: 0.7, bolts: true, fringe: { florets: 104, rows: 3, brush: 0.4, show: 0.75, pale: 0.35, round: true } },
    // The Philadelphia fleabane (V4.80): twice the rays again and half as broad;
    // its shut buds hang from the ends of their stalks (`nod`, metres of stalk
    // curled over), a stem leaf clasps the stem with two round ears (`ears`:
    // how far behind it the leaf begins, of its length),
    // and the straps at the ground, in one rosette, are scalloped (`teeth`).
    'erigeron philadelphicus': {
      skin: 'pubescent', ray0: '#f6e0ee', ray1: '#d289c4', rayB: '#d3a2cb', rays: [124, 20], reach: [1.3, 0.4], broad: 0.12, old: 0.9,
      stems: [3, 3, 2], out: 0.1, lean: 0.24, head: 0.0047, leaves: [9, 4], vary: [0.74, 0.24],
      leaf: { len: 0.15, most: 0.088, wide: 0.38, foot: 0.6, stalk: 0, teeth: 3, fade: 0.65, peak: 0.24, droop: 0.2 }, ears: 0.12,
      basal: 20, ground: { strap: true, crowns: 1, most: 0.155, len: 0.26, wide: 0.29, peak: 0.68, foot: 0.2, base: 1.3, tip: 0.5, teeth: 6 },
      branches: [7, 3], fork: 0.5, side: 2, red: 0, green: '#4c8634', thick: 1.35, stem0: '#75904a',
      disc: ['#ffdc10', '#a08a4a', '#d79c04'], cup0: '#c3cc92', cup1: '#6f8a3c',
      flat: true, from: [0.71, 0.22], tilt: 0.55, bolts: true, nod: 0.022, fringe: { florets: 66, rows: 2, brush: 0.3, show: 0.3, pale: 0.85, eye: '#f7b90a' },
      mix: { full: [0.32, 0.6, 0.08, 0] } },
    // The Arctic aster (V4.80): a low one, its stems lying out from the root and
    // turning up (`lean`; `low`: how many times as wide as tall it is, and given less
    // room than that it leans less and stands closer). Its disc is a third of the
    // head and is seen floret by floret (`crown`: how many; `lip`: the colour of an
    // old one's rim), for that is where its age shows: gold cups round a shut middle,
    // then dark red among the gold, then a raspberry ball with half its rays gone.
    // `idle`: the share of its stems that are leaves only, and shorter. `blunt`: how
    // far a ray narrows to its end (half, where a kind does not say), and `steps` the
    // pieces it is drawn in.
    'eurybia sibirica': {
      ray0: '#c4b0ea', ray1: '#9f86d6', rayB: '#b7a4dc', rays: [16, 5], reach: [2.17, 0.48], broad: 0.54, old: 0.9, eye: 1.7, crown: 64, lip: '#efcfae', blunt: 0.45, steps: 5,
      stems: [28, 25, 8], out: 0.37, lean: 0.62, low: 2, head: 0.0055, leaves: [14, 5], vary: [0.64, 0.34], idle: 0.36,
      leaf: { len: 0.24, most: 0.075, wide: 0.27, foot: 0.24, stalk: 0, teeth: 0, fade: 0.3, peak: 0.56, droop: 0.24, tip: 0.6, rows: 8 },
      basal: 0, branches: [2, 1], few: true, fork: 0.6, side: 0, red: 0.85, green: '#46683f', thick: 0.55, stem0: '#5f3a3e',
      disc: ['#f2b416', '#9c2f4b', '#8a6a1c'], cup0: '#8f8a6a', cup1: '#6a3a52', shag: true, strap: true, droop: 0.55,
      flat: true, from: [0.52, 0.28], tilt: 0.45 },
    // The flat-topped white aster (V4.80). Two heads in five centimetres, a hundred
    // to a stem, so each is built at a middling price (`mid`: `knobs` the florets that
    // are seen of its disc, and how `proud` they stand; `deep` its cup, `down` the band
    // of white hairs that shows over it, `dome` how high the disc stands, `puff` how far
    // it swells as it ages, `turn` the age at which it does). They stand in one level
    // plate at the top of an unbranched stem (`plate`: how wide, its branches and the
    // heads of each, how far below the level a branch forks, the share of the stem they
    // leave it in, how far the plate's edge falls; and the smaller plates on branches
    // beneath it, `wings`).
    // `autumn`: a leaf's colour by stage; `wine`: what is left of its red, green and blue,
    // for the season browns every herb's leaf (01d-season.js) and these go crimson.
    'doellingeria umbellata': {
      ray0: '#f4f5ee', ray1: '#ffffff', rayB: '#e8e9dd', rays: [7, 3], reach: [2.7, 0.8], broad: 1.22, old: 0.5, eye: 1.45,
      stems: [5, 5, 3], out: 0.32, lean: 0.12, head: 0.0023, leaves: [36, 10], vary: [0.82, 0.16],
      leaf: { len: 0.1, most: 0.13, wide: 0.26, foot: 0.12, stalk: 0.02, teeth: 0, fade: 0.25, peak: 0.46, droop: 0.3, tip: 1.15, rows: 7 },
      basal: 0, branches: [0, 0], red: 0.1, green: '#527f3c', thick: 1.35, stem0: '#7d5a48', autumn: { late: '#741a3a' }, wine: [0.84, 0.59, 0.78],
      disc: ['#ffd60a', '#cfba78', '#d39a10'], cup0: '#b7c388', cup1: '#6f8f4c',
      mid: { knobs: 17, proud: 1.25, deep: 1.7, down: 0.9, dome: 0.55, puff: 0.35, turn: 0.35 },
      plate: { wide: 0.088, nodes: [8, 5], heads: [6, 3], drop: 0.045, from: 0.17, dome: 0.025, wings: [2, 1] },
      mix: { flower: [0.22, 0.72, 0.06, 0], late: [0, 0.42, 0.4, 0.18] } },
    // The marsh aster (V4.80): slender purple stems, each alone, with grass-narrow
    // leaves held up along them and a few heads to a dozen on wiry branches.
    // `deep`: how deep a head's cup is, of its radius (one and a half, where a kind
    // does not say); a leaf's `lean`: how far off the stem it stands, radians.
    'symphyotrichum boreale': {
      ray0: '#f1f1ee', ray1: '#ffffff', rayB: '#e4e1ec', rays: [23, 8], reach: [2.19, 0.48], broad: 0.42, old: 0.9, eye: 1.4, crown: 40, lip: '#eab066', blunt: 0.4, steps: 4,
      stems: [13, 12, 5], out: 0.36, lean: 0.16, head: 0.0034, leaves: [13, 5], vary: [0.74, 0.24],
      leaf: { len: 0.16, most: 0.095, wide: 0.05, foot: 0.6, stalk: 0, teeth: 0, fade: 0.4, peak: 0.4, droop: 0.12, rows: 3, lean: 0.6 },
      basal: 0, branches: [6, 2], few: true, fork: 0.62, side: 1, red: 0.85, green: '#5f7a48', thick: 0.42, stem0: '#7a2f4a',
      disc: ['#ffd216', '#a8582a', '#c9950f'], cup0: '#b9c78c', cup1: '#5f7f42', deep: 2, shag: true, strap: true, droop: 0.1,
      flat: true, from: [0.6, 0.3], tilt: 0.4 },
    // The leafy aster (V5.15). `shag`: how many bracts stand off its bell, how long (of the bell's height), how wide (of its
    // radius) and how far off, radians.
    'symphyotrichum foliaceum': {
      ray0: '#cbc5f3', ray1: '#a69ce8', rayB: '#b5ade9', spent: '#7a64a8', rays: [34, 8], reach: [2.75, 0.45], broad: 0.52, old: 0.75, eye: 1.45, crown: 44, lip: '#ffd84a', blunt: 0.4, steps: 4,
      stems: [7, 6, 4], out: 0.24, lean: 0.2, head: 0.005, leaves: [13, 7], vary: [0.72, 0.26],
      leaf: { len: 0.15, most: 0.085, wide: 0.3, foot: 0.72, stalk: 0, teeth: 0, fade: 0.35, peak: 0.42, droop: 0.15, tip: 0.95, lean: 0.75 },
      basal: 9, ground: { most: 0.11, len: 0.19, wide: 0.24, stalk: 0.45, peak: 0.6, foot: 0.22 },
      branches: [4, 2], fork: 0.5, side: 0, red: 0.3, green: '#5f8f42', thick: 0.75, stem0: '#7a5648',
      disc: ['#ffd326', '#d09232', '#cf9d18'], cup0: '#b3c987', cup1: '#6b9648', deep: 1.35, shag: { n: 9, len: 1.75, wide: 0.86, off: 0.7 }, strap: true, droop: 0.12,
      flat: true, from: [0.58, 0.28], tilt: 0.45 },
    // The white prairie aster (V4.80): the many-flowered aster's habit (`wand`), low and
    // leaning, with heads half as large again (`mid`), a column of them to a stem
    // (`wand.end`: how many stand on the stem's own end).
    // `scroll`: its spent rays roll up short and stay.
    'symphyotrichum falcatum': {
      ray0: '#f3f3ee', ray1: '#ffffff', rayB: '#e8e2e6', rays: [13, 5], reach: [2.6, 0.6], broad: 0.8, old: 0.5, eye: 1.2,
      stems: [11, 10, 5], out: 0.3, lean: 0.62, low: 1.28, head: 0.0022, leaves: [66, 12], vary: [0.62, 0.36],
      leaf: { len: 0.075, most: 0.027, wide: 0.19, foot: 0.6, stalk: 0, teeth: 0, fade: 0.35, peak: 0.45, droop: 0.1, tip: 0.5, rows: 3, cols: 1 },
      basal: 0, branches: [2, 1], red: 0.5, green: '#74876a', thick: 0.36, stem0: '#7a4c40',
      disc: ['#ffd82e', '#b5835a', '#d3a42a'], cup0: '#b5c29a', cup1: '#6e8460',
      mid: { knobs: 11, deep: 1.9, dome: 0.5, puff: 0.2, turn: 0.3, scroll: true, ball: 4, fluff: 3 },
      wand: { heads: [5, 2], end: [21, 6], bare: 0.55, long: 0.36, from: 0.4, leaves: [18, 3], leaf: 0.014, stalk: [1.5, 5] },
      mix: { flower: [0.22, 0.7, 0.08, 0], late: [0.02, 0.48, 0.3, 0.2] } },
    // The two willow asters (V4.80): tall leafy patches, a long spray of heads over
    // the upper half of each stem. The western: lilac heads in stars of small leaves
    // (`bracts`: how many stand off a cup; `show`: the colour a bud opens with).
    // `arm`: how long its branches are, of the others'.
    'symphyotrichum hesperium': {
      ray0: '#a8a7f2', ray1: '#7d7be0', rayB: '#a29fe3', rays: [19, 7], reach: [2.8, 0.8], broad: 0.52, old: 0.5, eye: 1.3,
      stems: [8, 7, 4], out: 0.29, lean: 0.12, head: 0.0031, leaves: [30, 9], vary: [0.78, 0.2],
      leaf: { len: 0.09, most: 0.11, wide: 0.135, foot: 0.35, stalk: 0, teeth: 0, fade: 0.3, peak: 0.42, droop: 0.22, tip: 1.1, rows: 5 },
      basal: 0, branches: [10, 6], side: 2, from: [0.46, 0.5], arm: 0.8, red: 0.45, green: '#5f8150', thick: 0.8, stem0: '#74493c', leafy: true, tilt: 0.5,
      disc: ['#ffd02a', '#9c3f4a', '#c9942a'], cup0: '#b4c98a', cup1: '#5d8a3c',
      mid: { knobs: 14, deep: 1.9, dome: 0.5, puff: 0.15, turn: 0.3, bracts: 7, belly: 0.42, end: 0.24, show: '#b877b8' },
      mix: { flower: [0.4, 0.58, 0.02, 0], late: [0.08, 0.5, 0.2, 0.22] } },
    // The willow aster: smaller white heads, more of them, and in seed a ball of down each.
    'symphyotrichum lanceolatum': {
      ray0: '#f3f4ef', ray1: '#ffffff', rayB: '#e6e6de', rays: [21, 6], reach: [2.7, 0.6], broad: 0.6, old: 0.5, eye: 1.25,
      stems: [8, 7, 4], out: 0.31, lean: 0.19, head: 0.0026, leaves: [30, 9], vary: [0.76, 0.22],
      leaf: { len: 0.09, most: 0.115, wide: 0.15, foot: 0.3, stalk: 0, teeth: 0, fade: 0.35, peak: 0.42, droop: 0.3, tip: 1.1, rows: 4 },
      basal: 0, branches: [10, 6], side: 2, from: [0.44, 0.52], arm: 0.78, red: 0.4, green: '#4a7539', thick: 0.7, stem0: '#6f4538', leafy: true, tilt: 0.55,
      disc: ['#ffd62a', '#a53f22', '#c9981e'], cup0: '#bccb92', cup1: '#64894a',
      mid: { knobs: 11, deep: 1.7, dome: 0.5, turn: 0.35, ball: 11, fluff: 3.1, belly: 0.5, end: 0.42 } },
  };
  let T = KINDS['symphyotrichum laeve'];       // the kind being built
  function colours() {
    if (!T.C) {
      T.C = {
        ray0: handRgb(T.ray0), ray1: handRgb(T.ray1), rayB: handRgb(T.rayB),
        disc: handRgb(T.disc ? T.disc[0] : '#e3c540'), discOld: handRgb(T.disc ? T.disc[1] : '#8e3a58'),
        discDeep: handRgb(T.disc ? T.disc[2] : '#9a7a1e'),
        cup0: handRgb(T.cup0 || '#c6d2aa'), cup1: handRgb(T.cup1 || '#4f7b3a'),
        stem0: handRgb(T.stem0 || '#7a4a52'), stem1: handRgb('#7f9a66'), dry: handRgb('#7d6a55'),
        pappus: handRgb('#e9dcc4'), spent: handRgb(T.spent || '#9a8d86'),
      };
      if (T.fringe) Object.assign(T.C, { eye: handRgb(T.fringe.eye || '#ee9400'), straw: handRgb('#ecd489'), thread: handRgb('#e2d3b0'), button: handRgb('#a98455'), shut: handMix(handRgb('#f6efdc'), handRgb(T.ray0), 0.3) });
    }
    return T.C;
  }

  // The bell under a head, of bracts in rows: `open` 0 a shut bud, 1 under an
  // open head.
  function bell(B, o, ax, R, open, dry) {
    const C = colours(), h = R * (T.deep || 1.5), w = R * (0.78 + 0.3 * open);
    handLathe(B.pig, o, ax, B.whole()
      ? [[0, R * 0.3], [h * 0.3, w * 0.85], [h * 0.75, w], [h, w * (0.55 + 0.45 * open)], [h * (open ? 1 : 1.25), open ? w * 0.5 : 0]]
      : [[0, R * 0.3], [h * 0.7, w], [h * (open ? 1 : 1.25), open ? w * 0.5 : 0]],
              B.n(6, 4), (k) => handLit(dry ? C.dry : handMix(C.cup0, C.cup1, 0.15 + 0.3 * k), 0.2));
    if (!B.whole() || dry) return h;
    const G = T.shag && T.shag.n ? T.shag : null;
    for (let j = 0; T.shag && j < (G ? G.n : 10); j++) {
      // Narrow bracts that stand off the bell, their tips turned out; or leaves.
      const f = handRing(ax, G ? j * 6.2832 / G.n + 0.2 : j * 0.6283 + 0.2, (G ? G.off : 0.55) + 0.25 * (j % 2));
      handSheet(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, h * 0.25), _hdMul(f.r, w * 0.85))), f.t, _hdMul(f.n, 1), {
        len: h * (G ? G.len * (1 - 0.18 * (j % 3)) : 0.95), wid: R * (G ? G.wide : 0.2), rows: G ? 4 : 2, cols: G ? 2 : 1, profile: G ? handOutline(0.4, 0.62, 1, 1) : (x) => 1 - x * 0.9, bend: [0, -0.7],
        col: (x) => handLit(handMix(C.cup0, C.cup1, 0.3 + 0.7 * x), 0.2) });
    }
    for (let row = 0; row < (T.lite ? 1 : 2); row++) {
      for (let j = 0; j < 8; j++) {
        const f = handRing(ax, j * 0.7854 + row * 0.39, 0.12 + 0.1 * row);
        const at = _hdAdd(o, _hdAdd(_hdMul(ax, h * (0.2 + 0.36 * row)), _hdMul(f.r, w * (0.9 + 0.08 * row))));
        handSheet(B.pig, at, f.t, _hdMul(f.n, 1), {
          len: h * 0.36, wid: R * 0.42, rows: 1, cols: 1, profile: (x) => 1 - x * 0.95,
          col: (x) => handLit(handMix(C.cup0, C.cup1, 0.35 + 0.65 * x), 0.2) });
      }
    }
    return h;
  }

  // A head a centimetre across, of which a plant carries more than a thousand: a
  // cup with a bract or two standing off it, a disc with a few florets up, and
  // each ray one piece, narrow at its foot. Thirty triangles; a bud is twelve.
  function tinyHead(B, o, ax, R, state, dry, rnd) {
    // (In seed the cup has opened out flat under its brush.)
    const C = colours(), whole = B.whole(), h = R * (state === 'seed' ? 1.1 : 1.9), open = state !== 'bud', top = _hdAdd(o, _hdMul(ax, h));
    const green = (k) => handLit(dry ? handMix(C.dry, C.pappus, 0.3) : handMix(C.cup0, C.cup1, 0.3 + 0.5 * k), 0.2);
    handLathe(B.pig, o, ax, open ? [[0, R * 0.3], [h, R * 0.95]] : [[0, R * 0.35], [h * 0.75, R * 0.85]], whole ? 4 : 3, green);
    if (!open) {
      // The rays rolled up, white, in the mouth of a bud soon to open.
      const tip = handLit(dry ? C.dry : handMix(C.cup1, C.ray1, 0.35 + 0.65 * rnd()), 0.5);
      handStar(B.pig, _hdAdd(o, _hdMul(ax, h * 1.45)), ax, 0, 4, [R * 0.85, -h * 0.7], null, tip, green(1));
      return;
    }
    for (let j = 0; whole && j < 2; j++) {
      const f = handRing(ax, j * 2.6 + o[1] * 900, 0.75);
      handSliver(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, h * 0.45), _hdMul(f.r, R * 0.75))), f.t, _hdCross(f.t, f.n), h * 0.6, R * 0.5, 0, green(0), green(1));
    }
    if (state === 'seed') {
      for (let j = 0; j < (whole ? 3 : 1); j++) {
        handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, h * 0.5)), ax, _hdTurn(_hdPerp(ax), ax, j * 1.0472 + o[0] * 90), {
          len: R * 3.6, wid: R * 4.4, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
          col: () => handLit(dry ? handMix(C.pappus, C.dry, 0.35) : C.pappus, 0.95) });
      }
      return;
    }
    const old = state === 'spent' ? 1 : rnd(), eye = old > T.old ? C.discOld : C.disc, spent = state === 'spent';
    handStar(B.pig, _hdAdd(top, _hdMul(ax, R * 0.7)), ax, old * 6, whole ? 6 : 4, [R * 0.98, -R * 0.7], null, handLit(eye, 0.25), handLit(handMix(C.discDeep, eye, 0.4), 0.25));
    for (let j = 0; whole && j < 3; j++) {
      const d = handRing(ax, j * 2.0944 + old * 6, 0.35 + 0.12 * j).t;
      handSliver(B.pig, _hdAdd(top, _hdMul(d, R * 0.5)), d, _hdPerp(d), R * 0.75, R * 0.3, 1, handLit(C.disc, 0.4), handLit(j % 2 ? eye : C.disc, 0.4));
    }
    const n = whole ? T.rays[0] + Math.floor(rnd() * T.rays[1]) : 7;
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, (k + (rnd() - 0.5) * 0.5) / n * 6.2832, (spent ? 1.9 : 1.2) + 0.35 * rnd());
      if (whole && !spent) {
        handSliver(B.pig, _hdAdd(top, _hdMul(f.r, R * 0.6)), f.t, _hdCross(f.t, f.n), R * (T.reach[0] + T.reach[1] * rnd()), R * T.broad * 1.25, 1, handLit(C.ray0, 0.6), handLit(C.ray1, 0.6));
        continue;
      }
      handSheet(B.pig, _hdAdd(top, _hdMul(f.r, R * 0.7)), f.t, f.n, {
        len: R * (T.reach[0] + T.reach[1] * rnd()) * (spent ? 0.7 : 1), wid: R * T.broad * (whole ? 1 : 1.9), rows: 1, cols: 1,
        profile: (x) => 0.5 + 0.5 * x, bend: spent ? [0.1, 1.6] : [0.1, -0.25 - 0.3 * rnd()],
        col: (x) => handLit(spent ? handMix(C.ray0, C.spent, 0.5) : handMix(C.ray0, C.ray1, x), 0.6) });
    }
  }

  // A round end to the ray just drawn (V4.80): one corner more, past the middle of
  // its last edge. A strap without it looks cut with scissors.
  function rounded(part) {
    const n = part.pos.length / 3, at = (i) => part.pos.slice(3 * i, 3 * i + 3), a = at(n - 2), b = at(n - 1), m = _hdLerp(a, b, 0.5);
    const on = _hdUnit(_hdSub(m, _hdLerp(at(n - 4), at(n - 3), 0.5)));
    _hdVert(part, _hdAdd(m, _hdMul(on, 0.42 * _hdLen(_hdSub(b, a)))), part.col.slice(-4), 9, 0, part.back.slice(-3));
    part.idx.push(n - 2, n, n - 1);
  }

  // A fleabane's head (V4.80). Under it a shallow bowl of narrow bracts, all of
  // one length; on it a wide low disc set with florets, shut and orange in the
  // middle, open and yellow round them, the outermost pale and leaning out over
  // the rays' feet; and round that twice to four times an aster's rays, in two
  // layers. A bud is a round button and then a brush, its rays standing up shut.
  // Spent, the rays shrivel where they are; in seed it is a bristly button.
  function fringed(B, o, ax, R, state, dry, rnd) {
    const C = colours(), F = T.fringe, whole = B.whole(), turn = rnd() * 6.283;
    const shut = state === 'bud', gone = state === 'spent', up = state === 'brush', e = T.eye || 1;
    const r = R * (shut ? 0.84 : up ? 0.8 : 1), h = r * (shut ? 1.5 : 0.95), top = _hdAdd(o, _hdMul(ax, h * 0.92));
    const green = (k) => handLit(dry ? handMix(C.dry, C.button, 0.4 * k) : handMix(C.cup1, C.cup0, 0.15 + 0.6 * k), 0.2);
    // (Shut, the tips of its rays show over the bowl as a pale dome: `F.show`, how much of it.)
    handLathe(B.pig, o, ax, shut ? [[0, r * 0.25], [h * 0.22, r * 0.8], [h * 0.5, r], [h * 0.52, r * 0.97], [h * 0.82, r * 0.7], [h, 0]]
      : whole ? [[0, r * 0.22], [h * 0.3, r * 0.78], [h * 0.7, r], [h, r]] : [[0, r * 0.22], [h, r]], B.n(shut ? 9 : 10, 4),
              (k) => (shut && k > 0.55 && !dry ? handLit(handMix(C.cup0, C.shut, F.show), 0.4) : green(shut ? k * 0.8 : k)));
    for (let j = 0; whole && j < 22; j++) {
      const f = handRing(ax, turn + j * 0.2856, 0), a = _hdAdd(o, _hdAdd(_hdMul(ax, h * 0.2), _hdMul(f.r, r * 0.8)));
      const b = _hdAdd(o, _hdAdd(_hdMul(ax, h * (shut ? 0.68 : 1.08)), _hdMul(f.r, r * (shut ? 0.97 : 1.1)))), v = _hdSub(b, a), l = _hdLen(v);
      handKite(B.pig, a, _hdMul(v, 1 / l), _hdCross(ax, f.r), l, r * 0.2, 0.45, green(0.3 + 0.4 * (j % 2)), green(1.1));
    }
    for (let j = 0; whole && shut && !dry && j < 15; j++) {
      // The rays' own ends, folded over the dome every way.
      const f = handRing(ax, turn + j * 2.39996, 1.1 - 0.9 * Math.sqrt((j + 0.5) / 15));
      handKite(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, h * (0.6 + 0.3 * (j % 5) / 5)), _hdMul(f.r, r * (0.92 - 0.1 * (j % 5))))), _hdUnit(_hdSub(_hdMul(ax, 1.1), _hdMul(f.r, 0.7))), _hdCross(ax, f.r), r * 0.72, r * 0.24, 0.6,
               handLit(handMix(C.cup0, C.shut, F.show), 0.5), handLit(handMix(C.shut, C.ray1, 0.3), 0.5));
    }
    if (shut) return;
    if (state === 'seed') {
      const tan = (k) => handLit(handMix(dry ? C.dry : C.button, C.pappus, 0.1 + 0.4 * k), 0.4);
      handLathe(B.pig, top, ax, [[0, R * 0.8], [R * 0.2, R * 0.66], [R * 0.36, R * 0.36], [R * 0.4, 0]], B.n(9, 4), (k) => _hdMul(tan(k - 0.3), 0.8));
      for (let j = 0; whole && j < 12; j++) {
        // Its down, short and close, over a dome of seeds.
        const f = handRing(ax, turn + j * 2.39996, 0.1 + 1.15 * Math.sqrt(j / 12));
        handSheet(B.fuzz, _hdAdd(top, _hdMul(f.t, R * 0.1)), f.t, f.n, { len: R * 1.3, wid: R * 1.7, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => tan(1.5) });
      }
      return;
    }
    // The rays. Of a brush only every other one is drawn: they hide each other.
    const n = B.n(T.rays[0] + Math.floor(rnd() * T.rays[1]), 11);
    for (let k = 0; k < n; k += up && whole ? 2 : 1) {
      const low = k % 2, f = handRing(ax, turn + (k + (rnd() - 0.5) * 1.5) / n * 6.2832, up ? 0.08 + 0.3 * rnd() : gone ? 1.0 + 0.9 * rnd() : (low ? 1.48 : 1.22) + 0.24 * rnd());
      const curl = rnd() < 0.04 ? 1.0 : 0, hang = 0.12 + 0.42 * rnd(), tw = (rnd() - 0.5) * (gone ? 3 : 0.9), sh = 0.86 + 0.22 * rnd();
      handSheet(B.pig, _hdAdd(top, _hdAdd(_hdMul(f.r, r * (up ? 0.72 : 0.9) * e), _hdMul(ax, R * (low ? -0.06 : 0.02)))), f.t, f.n, {
        len: R * (T.reach[0] + T.reach[1] * rnd()) * (up ? 0.62 : gone ? 0.85 : 1), wid: R * T.broad * (0.8 + 0.4 * rnd()) * (whole ? (gone ? 0.6 : 1) : T.rays[0] / 15), rows: B.n(gone ? 4 : F.rows, 1), cols: 1,
        // A strap, half as wide where it starts and closing over its last quarter to a blunt end.
        profile: (x) => (x < 0.3 ? 0.5 + 0.5 * Math.sin(5.236 * x) : x < 0.76 ? 1 : 1 - (F.round ? 0.28 : 0.5) * Math.pow((x - 0.76) / 0.24, 2)),
        bend: gone ? [0.3, 2.4 * rnd()] : up ? [0, 0.35] : curl ? (x) => 0.1 + curl * x * x : [0.1, -hang], twist: (x) => tw * x,
        // One edge in its neighbour's shade, and no two of one tint: so each is seen from the next.
        col: (x, u) => handLit(_hdMul(gone ? handMix(C.ray0, C.thread, F.pale) : handMix(up ? C.shut : C.ray0, C.ray1, Math.pow(x, up ? 3 : 1.3)), sh * (1 + 0.09 * u)), 0.5), back: () => (gone ? handMix(C.rayB, C.thread, F.pale) : up ? C.shut : C.rayB) });
      if (F.round && whole && !gone && !up) rounded(B.pig);
    }
    if (up) return;
    handLathe(B.pig, top, ax, whole ? [[-R * 0.1, R * 0.98 * e], [R * 0.1, R * 0.88 * e], [R * 0.26, R * 0.5 * e], [R * 0.32, 0]] : [[-R * 0.1, R * 0.98 * e], [R * 0.32, 0]],
              B.n(12, 5), (k) => handLit(gone ? handMix(C.discOld, C.discDeep, 0.3) : whole ? handMix(C.discDeep, C.eye, 0.35 + 0.5 * k) : C.disc, 0.2));
    for (let i = 0; whole && i < F.florets; i++) {
      // Each a bright point with its sides in shade, so that they are dots and not a quilt.
      const q = Math.sqrt((i + 0.5) / F.florets), f = handRing(ax, turn + i * 2.39996, 0.1 + 0.5 * q), s = R * e * (q < 0.4 ? 0.95 : 1.12) / Math.sqrt(F.florets);
      const at = _hdAdd(top, _hdAdd(_hdMul(f.r, R * 0.96 * e * q), _hdMul(ax, R * (0.33 - 0.32 * q * q)))), c = gone ? handMix(C.discOld, C.straw, 0.5 * rnd()) : handMix(C.eye, C.disc, 2.2 * q);
      handStar(B.pig, _hdAdd(at, _hdMul(f.t, s * (0.8 + 0.6 * rnd()))), f.t, i, 4, [s, -s * 1.2], null, handLit(c, 0.4), handLit(handMix(c, C.discDeep, 0.75), 0.2));
    }
    for (let i = 0; whole && !gone && i < F.florets * 0.6; i++) {
      // The outermost are pale and lean out over the rays' feet.
      const f = handRing(ax, turn + i * 2.39996, 0.75 + 0.55 * rnd());
      handSliver(B.pig, _hdAdd(top, _hdAdd(_hdMul(f.r, R * e * (0.8 + 0.14 * rnd())), _hdMul(ax, R * 0.08))), f.t, _hdCross(f.t, f.n), R * (0.24 + 0.14 * rnd()), R * 0.1, 1, handLit(C.disc, 0.4), handLit(C.straw, 0.5));
    }
  }

  // A strap of a leaf at the ground (V4.80): narrow for a third of its length and
  // more, widest well past its middle, round at its end (`tip`: 0.5 is half an
  // oval, more is drawn out), its margin smooth or shallowly scalloped in its
  // outer half (`teeth`).
  function strap(B, at, dir, up, len, G, bend, shade) {
    const teeth = B.whole() ? G.teeth : 0, rows = B.n(teeth ? 2 * teeth + 8 : 14, 3);
    const out = (x) => (x < G.peak ? G.foot + (1 - G.foot) * Math.pow(Math.sin(1.5708 * x / G.peak), G.base) : Math.pow(Math.max(0, 1 - Math.pow((x - G.peak) / (1 - G.peak), 2.2)), G.tip));
    handSheet(B.leaf, at, dir, up, { len: len, wid: len * G.wide * B.n(1, 1.3), rows: rows, cols: 2, bend: bend, cup: 0.3, uv: 'leaf',
                                     profile: teeth ? (x) => out(x) * (1 + 0.055 * Math.cos(3.1416 * rows * x) * Math.max(0, Math.min(1, x * 4 - 1.4))) : out,
                                     col: (x) => { const v = shade * (0.9 + 0.12 * x); return [v * 0.97, v, v * 0.9]; } });
  }

  // A ray in one piece: narrow at its foot, broadest at `belly` (three fifths), `end`
  // of that (half) at its end, and falling a share `sag` of its length by then. One edge is in shade, so
  // that two white ones side by side are two. Four triangles.
  function oar(part, p, t, n, len, wid, sag, c0, c1, belly, end) {
    const s = _hdCross(t, n), at = part.pos.length / 3;
    for (const [x, w] of [[0, 0.46], [belly || 0.6, 1], [1, end || 0.52]]) {
      const m = _hdAdd(p, _hdAdd(_hdMul(t, len * x), _hdMul(n, -len * sag * x * x))), c = handMix(c0, c1, x);
      _hdVert(part, _hdAdd(m, _hdMul(s, wid * w * 0.5)), handLit(c, 0.55), 9, 0);
      _hdVert(part, _hdAdd(m, _hdMul(s, -wid * w * 0.5)), handLit(_hdMul(c, 0.88), 0.55), 9, 0);
    }
    part.idx.push(at, at + 1, at + 3, at, at + 3, at + 2, at + 2, at + 3, at + 5, at + 2, at + 5, at + 4);
  }

  // A head of about two centimetres, of which a plant carries some hundreds
  // (`mid`, V4.80): its cup, its rays each an oar, and a disc with some of its
  // florets seen, as knobs that turn colour from the edge inward. A hundred to a
  // hundred and fifty triangles open, forty shut, thirty in seed.
  function midHead(B, o, ax, R, state, dry, rnd) {
    const C = colours(), M = T.mid, whole = B.whole(), turn = rnd() * 6.2832, seed = state === 'seed', spent = state === 'spent';
    const h = R * M.deep * (seed ? 0.75 : 1), n6 = B.n(6, 4), peep = state === 'bud' ? rnd() : 1;
    const green = (k) => handLit(dry ? handMix(C.dry, C.pappus, 0.3 * k) : handMix(C.cup1, C.cup0, k), 0.25);
    for (let j = 0; whole && !dry && j < (M.bracts || 0); j++) {
      const f = handRing(ax, turn + j * 0.898, 0.55 + 0.3 * (j % 2));
      handKite(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, h * 0.25), _hdMul(f.r, R * 0.6))), f.t, _hdCross(f.t, f.n), h * 1.15, R * 0.5, 0.4, green(0.1), green(0.5));
    }
    if (state === 'bud') {
      // Shut; or, soon to open, with the ends of its rays standing out of it.
      const b = 0.72 + 0.26 * peep, show = M.show ? handRgb(M.show) : C.ray1;
      handLathe(B.pig, o, ax, whole ? [[0, R * 0.3], [h * 0.4, R * 0.95 * b], [h * 0.9, R * 0.85 * b], [h * 1.1, R * 0.6 * b]] : [[0, R * 0.3], [h, R * b]], n6, green);
      handStar(B.pig, _hdAdd(o, _hdMul(ax, h * (1.25 + 0.5 * peep))), ax, turn, n6, [R * 0.62 * b, -h * (0.17 + 0.5 * peep)], null,
               handLit(dry ? C.dry : handMix(C.cup0, show, peep * 1.6), 0.5), handLit(dry ? C.dry : handMix(C.cup0, show, peep * 0.8), 0.4));
      return;
    }
    const down = (M.down || 0) * R * (seed ? 0 : 1), top = _hdAdd(o, _hdMul(ax, h + down));
    handLathe(B.pig, o, ax, whole ? [[0, R * 0.3], [h * 0.45, R * 0.92], [h, R], ...(down ? [[h + down, R * 1.3]] : [])] : [[0, R * 0.3], [h + down, R]], n6,
              (k) => (down && k > 0.9 ? handLit(C.pappus, 0.6) : green(k)));
    if (seed) {
      // Its down, spread to a ball.
      const m = whole ? M.ball || 5 : 3, l = R * (M.fluff || 3.2);
      if (M.ball > 6) {
        handLathe(B.pig, o, ax, whole ? [[h * 0.5, R * 0.5], [h * 0.6 + l * 0.22, l * 0.52], [h * 0.6 + l * 0.58, l * 0.5], [h * 0.6 + l * 0.85, 0]] : [[h, l * 0.7], [h + l * 0.8, 0]], n6,
                  (k) => handLit(_hdMul(C.pappus, (dry ? 0.72 : 0.84) + 0.16 * k), 0.7));
      }
      for (let j = 0; j < m; j++) {
        const f = handRing(ax, turn + j * 2.39996, 0.1 + 1.3 * Math.sqrt(j / m));
        handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, h * 0.7)), f.t, f.n, { len: l, wid: l * 0.95, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
                                                                     col: () => handLit(_hdMul(dry ? handMix(C.pappus, C.dry, 0.3) : C.pappus, 0.85 + 0.15 * (j % 3)), 0.95) });
      }
      return;
    }
    const old = spent ? 1 : rnd(), w = R * 0.9 * (T.eye || 1) * (1 + (M.puff || 0) * old), up = w * M.dome * (1 + 0.5 * old), N = whole ? M.knobs : 0;
    const c = (a) => handMix(C.disc, C.discOld, (a - M.turn) * 3);
    handStar(B.pig, _hdAdd(top, _hdMul(ax, up * 0.9)), ax, turn, B.n(8, 5), [w, -up * 0.9], null, handLit(whole ? handMix(C.discDeep, c(old), 0.65) : c(old), 0.3), handLit(C.discDeep, 0.2));
    for (let i = 0; i < N; i++) {
      const q = Math.sqrt((i + 0.5) / N), f = handRing(ax, turn + i * 2.39996, 0.1 + 1.25 * q * q), s = w * 1.12 / Math.sqrt(N), k = c(old * 1.4 - 0.45 * (1 - q) + 0.1 * (i % 3 - 1));
      const at = _hdAdd(top, _hdAdd(_hdMul(f.r, w * 0.9 * q), _hdMul(ax, up * (1 - Math.pow(q, 2.4)))));
      handStar(B.pig, _hdAdd(at, _hdMul(f.t, s * (0.5 + 0.9 * rnd()) * (M.proud || 0.8))), f.t, i, 4, [s * 0.86, -s * (M.proud || 0.8)], null, handLit(k, 0.4), handLit(handMix(k, C.discDeep, 0.5), 0.25));
    }
    const n = B.n(T.rays[0] + Math.floor(rnd() * (T.rays[1] + 0.99)), Math.min(8, T.rays[0]));
    for (let k = 0; k < n; k++) {
      if (spent && !M.scroll && rnd() < 0.35) continue;
      const f = handRing(ax, turn + (k + (rnd() - 0.5) * 0.6) / n * 6.2832, spent ? (M.scroll ? 0.9 : 1.7) + 0.5 * rnd() : 1.22 + 0.34 * rnd()), v = 0.9 + 0.1 * rnd();
      oar(B.pig, _hdAdd(top, _hdMul(f.r, w * 0.72)), f.t, f.n, R * (T.reach[0] + T.reach[1] * rnd()) * (!spent ? 1 : M.scroll ? 0.4 : 0.75), R * T.broad * (whole ? 0.85 + 0.3 * rnd() : 1.9),
          !spent ? 0.05 + 0.25 * rnd() : M.scroll ? 0.95 : 0.5, _hdMul(spent ? handMix(C.ray0, C.spent, 0.35) : C.ray0, v), _hdMul(spent ? handMix(C.ray1, C.spent, 0.35) : C.ray1, v), M.belly, M.end);
    }
  }

  // A disc seen floret by floret (`crown`, V4.80), each a little cup with a bright
  // rim. They open from the edge inward and turn from the edge inward; and as they
  // turn the disc fills out into a ball.
  function crown(B, top, ax, R, old) {
    const C = colours(), N = T.crown, w = R * 0.62 * T.eye, up = w * (0.4 + 0.75 * Math.max(0, old - 0.35)), lip = handRgb(T.lip);
    handLathe(B.pig, top, ax, [[-R * 0.03, Math.max(w * 0.94, R * 1.1)], [up * 0.5, w * 0.86], [up * 0.86, w * 0.42], [up * 0.94, 0]], 10,
              (k) => handLit(old > 0.75 ? _hdMul(C.discOld, 0.7) : handMix(_hdMul(C.discOld, 0.7), C.discDeep, k + 0.9 - old), 0.25));
    for (let i = 0; i < N; i++) {
      const q = Math.sqrt((i + 0.5) / N), f = handRing(ax, i * 2.39996 + old * 9, 0.1 + 1.1 * q * q), s = w * 1.05 / Math.sqrt(N) * (0.85 + 0.3 * ((i * 7) % 5) / 5);
      const at = _hdAdd(top, _hdAdd(_hdMul(f.r, w * 0.97 * q), _hdMul(ax, up * (1 - Math.pow(q, 2.6))))), age = old * 1.5 - 0.65 * (1 - q) + 0.16 * ((i * 3) % 4 - 1.5) / 4;
      if (age < 0) handStar(B.pig, _hdAdd(at, _hdMul(f.t, s * 0.9)), f.t, i, 5, [s * 0.8, -s * 0.8], null, handLit(handMix(C.discDeep, C.disc, 0.5), 0.3), handLit(C.discDeep, 0.2));
      else handStar(B.pig, _hdAdd(at, _hdMul(f.t, s * 0.3)), f.t, i, 5, [s, s * 1.1], null, handLit(age > 0.62 ? _hdMul(C.discOld, 0.75) : C.discDeep, 0.2), handLit(age > 0.62 ? handMix(C.discOld, lip, (i % 3) * 0.4) : C.disc, 0.45));
    }
  }

  // A head at `o` facing `ax`. `state`: 'bud', 'open', 'spent' (the rays
  // curled and grey) or 'seed' (the brush).
  function head(B, o, ax, R, state, dry, rnd) {
    if (T.tiny) { tinyHead(B, o, ax, R, state, dry, rnd); return; }
    if (T.mid) { midHead(B, o, ax, R, state, dry, rnd); return; }
    if (T.fringe) { fringed(B, o, ax, R, state, dry, rnd); return; }
    const C = colours();
    if (state === 'bud') {
      const h = bell(B, o, ax, R * 0.8, 0, dry);
      handLathe(B.pig, _hdAdd(o, _hdMul(ax, h * 0.9)), ax, [[0, R * 0.4], [R * 0.5, R * 0.3], [R * 0.9, 0]], B.n(6, 4),
                () => handLit(C.ray1, 0.5));
      return;
    }
    const h = bell(B, o, ax, R, 1, dry), top = _hdAdd(o, _hdMul(ax, h));
    if (state === 'seed') {
      const n = B.n(9, 4);
      for (let j = 0; j < n; j++) {
        const f = handRing(ax, j * 2.39996, 0.15 + 0.5 * (j / n));
        handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, h * 0.6)), f.t, f.n, {
          len: R * 3.2, wid: R * 2.6, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
          col: () => handLit(dry ? handMix(C.pappus, C.dry, 0.3) : C.pappus, 0.95) });
      }
      return;
    }
    // The disc: small, yellow where it has just opened, red-purple where older.
    const old = state === 'spent' ? 1 : rnd(), e = T.eye || 1, florets = T.crown && B.whole();
    if (florets) crown(B, top, ax, R, old);
    else handLathe(B.pig, top, ax, B.whole() ? [[-R * 0.15, R * 0.62 * e], [R * 0.12, R * 0.6 * e], [R * 0.34, R * 0.36 * e], [R * 0.42, 0]]
      : [[-R * 0.15, R * 0.62 * e], [R * 0.42, 0]], B.n(T.eye ? 10 : 6, 4),
              (k, an) => handLit(handMix(C.discDeep, old > T.old ? C.discOld : C.disc, 0.4 + 0.6 * k), 0.2));
    if (B.whole() && !florets) {
      const per = T.eye ? Math.round(11 * T.eye) : 10;   // a wide disc shows more of its florets
      for (let i = 0; i < (T.eye ? per : T.lite ? 6 : 10); i++) {
        const d = handRing(ax, i * 2.39996, 0.1 + 0.85 * Math.sqrt((i + 0.5) / per)).t;
        const red = old > 0.25 && (i * 7 + Math.floor(old * 10)) % 10 < old * 9 && i < per * (0.3 + old);
        handLathe(B.pig, _hdAdd(top, _hdMul(d, R * 0.3 * e)), _hdUnit(_hdAdd(d, _hdMul(ax, 1.2))),
                  [[0, R * 0.11], [R * 0.3, R * 0.12], [R * 0.42, 0]], 3,
                  () => handLit(red ? C.discOld : C.disc, 0.3));
      }
    }
    // The rays: straps with blunt ends, unevenly spaced, some on edge.
    const n = B.n(T.rays[0] + Math.floor(rnd() * T.rays[1]), Math.max(9, Math.round(T.rays[0] * 0.4))), spent = state === 'spent';
    for (let k = 0; k < n; k++) {
      if (florets && rnd() < (old - 0.68) * 1.7) continue;   // (its rays go as its disc turns)
      const f = handRing(ax, (k + (rnd() - 0.5) * 0.55) / n * 6.2832, 1.42 + 0.22 * rnd());
      const l = R * (T.reach[0] + T.reach[1] * rnd()) * (spent ? 0.75 : 1), tw = (rnd() - 0.5) * (rnd() < 0.2 ? 2.2 : 0.5);
      // A fresh ray hangs a little along its length; a kind's may curl up and in over its last quarter.
      const hang = spent ? 0 : (T.droop || 0.3) + 0.3 * rnd();
      handSheet(B.pig, _hdAdd(top, _hdMul(f.r, R * 0.5 * e)), f.t, f.n, {
        len: l, wid: R * T.broad * B.n(1, 2.3), rows: B.n(T.steps || T.strap ? T.steps || (T.rays[0] > 24 ? 3 : 4) : T.lite ? 2 : 3, 1), cols: 1,
        // A strap; where a head has so many (`lite`), each ends blunt at half its width. An oblong
        // one (`strap`) is as wide at three quarters of its length as at one, and blunt.
        profile: T.strap ? (x) => (x < 0.25 ? 0.55 + 0.45 * Math.sin(6.2832 * x) : x < 0.75 ? 1 : 1 - (T.blunt || 0.5) * Math.pow((x - 0.75) / 0.25, 2))
          : T.lite ? (x) => (x < 0.5 ? 0.6 + 0.4 * Math.sin(3.1416 * x) : 1 - 0.55 * Math.pow((x - 0.5) / 0.5, 2))
            : handOutline(0.55, 0.5, 0.42, 0.7),
        bend: spent ? [0.2, 1.9 + rnd()] : T.curl ? (x) => 0.12 - (0.12 + hang) * x + (x > 0.7 ? T.curl * (x - 0.7) / 0.3 : 0) : [0.12, -hang],
        cup: spent ? 1 : -0.4, twist: (x) => tw * x,
        col: (x, u) => {
          const c = spent ? handMix(C.ray1, C.spent, 0.55) : handMix(C.ray0, C.ray1, 0.2 + 0.8 * x);
          const v = 1 + 0.06 * Math.cos(u * 3.1);
          return [c[0] * v, c[1] * v, c[2] * v, T.lite ? 0.4 : 0.55];
        },
        back: () => (spent ? C.spent : C.rayB) });
      if (T.steps && B.whole() && !spent) rounded(B.pig);
    }
  }

  // A flat top (`plate`, V4.80) over the end of `pts`: branches that leave the stem
  // in its last part, the outermost lowest, each forking under the level into
  // stalks, and every head at that level whatever its branch.
  function plate(B, pts, K, nodes, wide, dry, put, leafOn, rnd) {
    const C = colours(), tip = handAlong(pts, 1).at, per = B.n(K.heads[0], K.heads[1]), c = handLit(dry ? C.dry : handMix(C.cup1, C.cup0, 0.2), 0.3), a0 = rnd() * 6.2832;
    for (let b = 0; b < nodes; b++) {
      const q = Math.sqrt((b + 0.35) / nodes), az = a0 + b * 2.39996, s = handAlong(pts, 1 - K.from * (0.2 + 0.8 * q)), level = tip[1] - K.dome * q * q;
      const g = [tip[0] + Math.cos(az) * wide * q, level - K.drop * (0.7 + 0.5 * rnd()), tip[2] + Math.sin(az) * wide * q], m = [_hdLerp(s.at, g, 0.72)[0], s.at[1] + (g[1] - s.at[1]) * 0.42, _hdLerp(s.at, g, 0.72)[2]];
      const bow = [0, 0.33, 0.66, 1].map((x) => _hdAdd(_hdAdd(_hdMul(s.at, (1 - x) * (1 - x)), _hdMul(m, 2 * x * (1 - x))), _hdMul(g, x * x)));
      handTube(B.pig, B.whole() ? bow : [bow[0], bow[2], bow[3]], (x) => 0.001 - 0.0004 * x, 3, c);
      if (!dry && B.whole()) { leafOn(s, az, 0.9, 0.055 - 0.02 * rnd(), 0.24); leafOn(handAlong(bow, 0.45), az + 2, 0.9, 0.035 - 0.012 * rnd(), 0.24); }
      for (let j = 0; j < per; j++) {
        const u = wide / Math.sqrt(nodes) * 1.05 * Math.sqrt((j + 0.4) / per), z = j * 2.39996 + b, e = [g[0] + Math.cos(z) * u, level - 0.006 + 0.014 * rnd(), g[2] + Math.sin(z) * u];
        const v = _hdSub(e, g), l = _hdLen(v), d = _hdMul(v, 1 / l);
        handKite(B.pig, g, d, _hdPerp(d), l, 0.0011 * B.n(1, 2), 0.5, c, c);
        put(e, _hdUnit(_hdLerp(d, [0, 1, 0], 0.4)));
      }
    }
  }

  // The wands of one stem: its own end, and branches from a third of the way
  // up, the long ones low, each rising, then leaning out; leafy, and set with
  // heads along its last half, close together and turned to its upper side. A
  // young plant's are leafy shoots.
  function wands(B, pts, len, i, mix, dry, put, rnd) {
    const Q = T.wand, n = B.n(T.branches[0], T.branches[1]);
    for (let b = 0; b <= n; b++) {
      let bp, bl;
      if (b === n) { bp = pts; bl = len; } else {
        const x = b / n, k = Q.from + (0.94 - Q.from) * x + 0.03 * rnd(), q = handAlong(pts, k), f = handRing(q.dir, b * 2.39996 + i * 2, 0.52 + 0.25 * rnd());
        bl = len * (Q.long * (1 - 0.72 * x)) * (0.8 + 0.4 * rnd()) * (mix ? 1 : 0.6);
        bp = handPath(q.at, f.t, _hdUnit(_hdAdd(_hdLerp(f.t, [0, 1, 0], 0.4), _hdMul(f.r, 0.3))), bl, B.n(5, 2), 1.6);
        handTube(B.pig, bp, (x) => 0.0008 - 0.0003 * x, 3, handLit(dry ? colours().dry : handMix(colours().stem0, colours().stem1, 0.55), 0.1));
        const nl = B.n(Math.round(Q.leaves[0] * (1.15 - 0.6 * x)), Q.leaves[1]);
        for (let l = 0; !dry && l < nl; l++) {
          const e = handAlong(bp, 0.03 + 0.95 * (l + 0.5) / nl), g = handRing(e.dir, l * 2.39996 + b, 0.85 + 0.3 * rnd());
          const sh = 0.8 + 0.3 * rnd();
          handSheet(B.leaf, e.at, g.t, g.n, { len: Q.leaf * (0.75 + 0.5 * rnd()), wid: Q.leaf * T.leaf.wide * B.n(1.15, 1.8), rows: 1, cols: 1,
                                              profile: (y) => 1 - 0.8 * y, bend: 0.05, uv: 'par', col: () => [sh * 0.97, sh, sh * 0.9] });
        }
      }
      if (!mix) continue;
      // The stem's own end carries a hand's breadth of them.
      const bare = b === n ? 1 - 0.13 / Math.max(0.2, bl / 0.8) : Q.bare, hs = b === n && Q.end ? B.n(Q.end[0], Q.end[1]) : B.n(b === n ? Q.heads[0] + 8 : Math.max(4, Math.round(Q.heads[0] * (0.5 + 0.55 * (1 - b / n)))), Q.heads[1]);
      for (let h = 0; h < hs; h++) {
        const e = handAlong(bp, bare + (1 - bare) * (h + 0.6) / hs), up = _hdUnit(_hdSub([0, 1, 0], _hdMul(e.dir, e.dir[1])));
        // Round the wand by turns, most of the way to its upper side; the last looks along it.
        const g = handRing(e.dir, h * 2.39996 + b, 1.2).r, face = h === hs - 1 ? e.dir : _hdUnit(_hdAdd(_hdAdd(g, _hdMul(up, 0.9)), _hdMul(e.dir, 0.55)));
        const at = _hdAdd(e.at, _hdMul(face, T.head * (Q.stalk[0] + Q.stalk[1] * rnd())));
        if (B.whole()) {
          const c = handLit(dry ? colours().dry : colours().cup1, 0.2);
          handKite(B.pig, e.at, face, _hdPerp(face), _hdLen(_hdSub(at, e.at)) * 1.1, 0.0009, 0.5, c, c);
        }
        put(at, face);
      }
    }
  }

  // The share of heads in each state, by stage: [bud, open, spent, seed].
  const STAGES = {
    leaf: null,
    budded: [1, 0, 0, 0],
    flower: [0.42, 0.58, 0, 0],
    full: [0.12, 0.76, 0.12, 0],
    late: [0, 0.38, 0.2, 0.42],
    seed: [0, 0, 0.1, 0.9],
    dry: [0, 0, 0, 1],
  };
  const STATES = ['bud', 'open', 'spent', 'seed'];

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const mix = (T.mix && T.mix[st]) || STAGES[st], dry = st === 'dry', R = T.head * B.n(1, 1.35);   // the bell's radius: a head 2.7 cm across
    const stems = B.n(o.v ? T.stems[1] : T.stems[0], T.stems[2]), L = T.leaf, th = T.thick || 1;
    let h = 0;
    // What the next head is doing: the states spread evenly over them, in a fixed scramble.
    const due = () => {
      const u = ((h * 0.618034) % 1);
      let acc = 0;
      for (let s = 0; s < 4; s++) {
        acc += mix[s];
        // A fleabane's bud is shut, or a brush.
        if (u < acc) return !s && T.fringe && (h * 0.7548777 + 0.3) % 1 < T.fringe.brush ? 'brush' : STATES[s];
      }
      return 'seed';
    };
    const put = (at, dir) => {
      if (!mix) return;
      const state = due();
      h++;
      head(B, at, dir, R, state, dry, rnd);
    };
    // Where a stalk that sets off along `d` looks at its end: up, or, where a
    // kind's heads each turn their own way (`tilt`), up and a little aside.
    const ends = (d, share) => {
      const e = _hdUnit(_hdLerp(d, [0, 1, 0], share));
      return T.tilt ? _hdTurn(e, handDir(rnd() * 6.2832, 0), T.tilt * Math.sqrt(rnd())) : e;
    };
    const late = T.tilt ? 2 : 1;
    // A stalk's last points, curled over where the bud it carries hangs (`nod`).
    const hung = (pts) => {
      if (!T.nod || !B.whole() || !mix || due() !== 'bud') return pts;
      const e = handAlong(pts, 1), a = rnd() * 6.2832;
      return pts.concat(handPath(e.at, e.dir, _hdUnit([Math.cos(a) * 0.7, -0.75, Math.sin(a) * 0.7]), T.nod * (0.8 + 0.4 * rnd()), 4, 1).slice(1));
    };
    const leafOn = (q, az, lean, len, wide) => {
      // (Where a leaf clasps its stem, `ears`, its broad foot starts behind it: the stem stands between two round lobes.)
      const f = handRing(q.dir, az, lean);
      handLeaf(B, T.ears ? _hdSub(q.at, _hdMul(f.t, len * T.ears)) : q.at, f.t, f.n, { len: len, wid: len * wide, stalk: len * L.stalk, peak: L.peak || 0.3, foot: L.foot, tip: L.tip || 1.3,
                                    teeth: len > 0.035 ? L.teeth : 0, rise: 0.25, droop: (L.droop || 0.25) + 0.3 * rnd(), fold: 0.3,
                                    shade: 0.82 + 0.22 * rnd(), rows: L.rows || (T.tiny ? 2 : 5), cols: L.cols || (T.tiny ? 1 : 2) });
    };
    // Leaves at the ground, where a kind keeps them: heart-shaped, pointed,
    // toothed, on long stalks (Lindley's), or the kind's own (`ground`).
    const G = T.ground || { most: 0.11, len: 0.13, wide: 0.62, stalk: 0.6, peak: 0.27, foot: 0.6 };
    for (let i = 0; !dry && G.strap && i < B.n(T.basal, Math.ceil(T.basal * 0.4)); i++) {
      // Straps round each of its crowns by turns: the outer ones long and lying out, the inner short and standing.
      const c = i % G.crowns, t = i / T.basal, az = Math.floor(i / G.crowns) * 2.39996 + c * 1.9 + 0.5 * rnd(), el = 0.1 + 0.85 * Math.pow(t, 1.6) + 0.22 * rnd();
      const rr = G.crowns > 1 ? W * T.out * 0.9 * Math.sqrt((c + 0.3) / G.crowns) : 0.006, at = c * 2.39996;
      strap(B, [Math.cos(at) * rr, 0.005, Math.sin(at) * rr], handDir(az, el), handDir(az, el + 1.571), Math.min(G.most, H * G.len) * (1.05 - 0.5 * t) * (0.8 + 0.4 * rnd()), G,
            [0.16, -0.12 - 0.3 * rnd() - 0.5 * t], 0.78 + 0.27 * rnd());
    }
    for (let i = 0; i < (dry || G.strap ? 0 : B.n(T.basal, Math.ceil(T.basal * 0.6))); i++) {
      const az = i * 2.39996 + 0.7, el = 0.35 + 0.4 * rnd(), len = Math.min(G.most, H * G.len) * (0.75 + 0.4 * rnd());
      handLeaf(B, [Math.cos(az) * 0.01, 0.004, Math.sin(az) * 0.01], handDir(az, el), handDir(az, el + 1.571), {
        len: len, wid: len * G.wide, stalk: len * G.stalk, peak: G.peak, foot: G.foot, tip: 1.25, teeth: 7, rise: 0.1,
        droop: 0.5 + 0.3 * rnd(), fold: 0.25, shade: 0.8 + 0.25 * rnd(), rows: 6, cols: 2 });
    }
    const tube = (pts, r0, r1, red) => handTube(B.pig, pts, (k) => r0 + (r1 - r0) * k, B.n(5, 3), (k) => {
      const c = dry ? C.dry : handMix(C.stem0, C.stem1, Math.min(1 - T.red, red + k * (1 - red) * 1.4));
      return [c[0], c[1], c[2], 0.1];
    });
    const room = T.low ? Math.min(1, W / H / T.low) : 1;
    for (let i = 0; i < (T.bolts && !mix ? 0 : stems); i++) {
      const az = i * 2.39996 + rnd() * 0.5, out = Math.sqrt((i + 0.5) / stems);
      const c0 = [Math.cos(az) * W * T.out * room * out, 0, Math.sin(az) * W * T.out * room * out];
      const idle = T.idle && (i * 0.618034 + 0.2) % 1 < T.idle;
      const len = H * (T.vary ? T.vary[0] + T.vary[1] * rnd() : 0.78 + 0.2 * rnd()) * (idle ? 0.62 : 1), d0 = handDir(az, 1.571 - 0.04 - T.lean * room * out);
      const pts = handPath(c0, d0, ends(d0, 0.6), len, B.n(8, 4), late);
      // (Under a plate the stem ends where its last branches leave it.)
      tube(T.plate && mix ? pts.slice(0, -1).concat([handAlong(pts, 1 - T.plate.from * 0.22).at]) : pts, 0.0028 * th, 0.0012 * Math.sqrt(th), 0);
      if (!dry) {
        const n = B.n(T.leaves[0], T.leaves[1]);
        for (let j = 0; j < n; j++) {
          const k = 0.07 + 0.7 * (j / (n - 1));
          leafOn(handAlong(pts, k), j * 2.39996 + i, (L.lean || 0.85) + 0.3 * rnd(),
                 Math.min(L.most, H * L.len) * (1 - L.fade * k) * (0.85 + 0.3 * rnd()), L.wide * B.n(1, 1.3));
        }
      }
      if (T.wand) { wands(B, pts, len, i, mix, dry, put, rnd); continue; }
      if (idle) continue;
      if (T.plate) {
        const K = T.plate;
        if (!mix) continue;
        plate(B, pts, K, B.n(K.nodes[0], K.nodes[1]), K.wide, dry, put, leafOn, rnd);
        for (let w = 0; w < B.n(K.wings[0], K.wings[1]); w++) {
          const q = handAlong(pts, 1 - K.from * (1.25 + 0.5 * rnd())), f = handRing(q.dir, i * 2.4 + w * 2.7, 0.75), bp = handPath(q.at, f.t, [0, 1, 0], len * (0.13 + 0.05 * rnd()), 4, 1);
          tube(bp, 0.0013, 0.0009, 0.5);
          plate(B, bp, { heads: K.heads, from: 0.3, drop: K.drop * 0.7, dome: K.dome * 0.5 }, 2, K.wide * 0.42, dry, put, leafOn, rnd);
        }
        continue;
      }
      put(handAlong(pts, 1).at, handAlong(pts, 1).dir);
      // The spray: branches from the upper half, each with a head at its tip and on side stalks.
      const most = mix ? B.n(T.branches[0], T.branches[1]) : 0, branches = T.few ? Math.floor(rnd() * (most + 0.999)) : most;
      for (let b = 0; b < branches; b++) {
        const k = (T.from ? T.from[0] + T.from[1] * (b / branches) : 0.5 + 0.42 * (b / branches)) + 0.03 * rnd(), q = handAlong(pts, k);
        const f = handRing(q.dir, b * 2.39996 + i * 2, (T.fork || 0.7) + 0.2 * rnd());
        // A branch a share of the stem long; in a flat-topped spray (`flat`) each reaches the top.
        const bl = T.flat ? len * (1 - k) * (0.8 + 0.25 * rnd()) : len * (0.22 - 0.13 * (b / branches)) * (0.8 + 0.4 * rnd()) * (T.arm || 1);
        const bp = handPath(q.at, f.t, ends(f.t, 0.55), bl, B.n(4, 2), late), bh = hung(bp);
        tube(bh, 0.0012 * Math.sqrt(th), 0.0008, 0.5);
        if (!dry && T.leafy) {
          // A tall kind's branches are leafy along their length.
          const nl = B.n(Math.max(2, Math.round(bl / 0.05)), 2);
          for (let l = 0; l < nl; l++) {
            leafOn(handAlong(bp, 0.08 + 0.8 * l / nl), l * 2.4 + b, 0.9 + 0.2 * rnd(), Math.min(0.08, bl * 0.3) * (1 - 0.5 * l / nl), L.wide);
          }
        } else if (!dry) { leafOn(handAlong(bp, 0.05), rnd() * 6, 1.0, 0.04, 0.22); leafOn(handAlong(bp, 0.45), rnd() * 6, 0.9, 0.025, 0.22); }
        const bt = handAlong(bh, 1);
        put(bt.at, bt.dir);
        const sides = T.side != null ? B.n(T.side, Math.min(1, T.side)) : T.leafy ? B.n(Math.min(6, Math.max(2, Math.round(bl / 0.06))), 2) : !B.whole() ? 1 : bl > 0.1 ? 3 : 2;
        for (let s = 0; s < sides; s++) {
          const q2 = handAlong(bp, T.flat ? 0.55 + 0.35 * s / sides : T.leafy ? 0.3 + 0.62 * s / sides : 0.35 + 0.22 * s), f2 = handRing(q2.dir, s * 2.6 + b, 0.6 + 0.3 * rnd());
          const sp = hung(handPath(q2.at, f2.t, ends(f2.t, 0.5),
                                   T.flat ? bl * (0.2 + 0.15 * rnd()) : (0.02 + 0.025 * rnd()) * (T.leafy ? 1.6 : 1) * (T.arm || 1), 2, late));
          tube(sp, 0.0008, 0.0007, 0.6);
          if (!dry && B.whole()) leafOn(handAlong(sp, 0.3), rnd() * 6, 0.9, 0.012, 0.22);
          const stp = handAlong(sp, 1);
          put(stp.at, stp.dir);
        }
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 8, p.bloom_end || 10);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.3) return 'flower';
    if (ph < 0.8) return 'full';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, leafAt: KINDS[key].autumn, skin: KINDS[key].skin, stage: stage,
      build: (B, o) => {
        T = KINDS[key]; build(B, o);
        if (T.autumn && T.autumn[o.stage]) B.leaf.col = B.leaf.col.map((c, i) => c * T.wine[i % 3]);
      },
      rises: { leaf: true, budded: true },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

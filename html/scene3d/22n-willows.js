// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The willows' catkin twig, made by hand: the Pussy Willow (V4.59, F369);
//    Bebb's, the Basket and the Sandbar Willow, and the Balsam Poplar (V4.62)
//
// *Salix discolor*. The owner, on the reference page, 21 December 2026:
// *"This one is unqiue in that it has buds that progressively open then turn
// into green fruit/seed heads. The white buds are the most distinct part of
// the pussy willow which i selected the colours for as a flower."*
// A willow is male or female, plant by plant. Asked which to draw, the owner
// answered, 22 December 2026: *"get both sexes made and mix them"*. So the
// model names two kinds, and a plant in a yard is one or the other by where
// it stands (22k-woodyparts.js woodyKindOf).
//
// The shrub itself is the body the app grows for it (03d-woody.js). This is
// the one part its model sets on that body's twig ends (22k-woodyparts.js),
// through its year: **a length of last year's twig with a catkin at every
// bud**, lying along the body's own twig and ending where it ends. Built on
// 15j-byhand.js's pen, from the photographs the owner picked (iNaturalist
// photo ids):
//
//   * **in bud** (49108731, 245558131): the catkins come before the leaves.
//     Each is a silver-white furry oval a centimetre to a centimetre and a
//     half long, sitting out of a dark bud scale that stays as a cup round
//     its foot, close against the twig and pointing along it; one at every
//     bud, turn and turn about round the twig, eight to ten on its last
//     quarter metre. The twig is slender and yellow-brown to red-brown, and
//     its last buds are small leaf buds;
//   * **a male's in flower** (63688620, the cluster photograph): two to four
//     centimetres long and standing off the twig, a brush of pale threads
//     each ending in a yellow anther, round a core that is still silver at
//     its tip; silver ones not yet open on the same twig. It drops when it
//     is spent;
//   * **a female's in flower** (372421342, 197480442): a grey-green cylinder
//     lengthening to three or four centimetres, its fur set all over with
//     small pale green flasks, each ending in a yellow-green stigma, dark
//     tips of scales between them; silver ones on the same twig;
//   * **a female's in seed** (499068171, the colour the owner clicked for
//     fruit): four to six centimetres long on a short stalk with two or three
//     small leaves, rows of narrow green flask-shaped seed cases standing out
//     all round a woolly axis, among the young leaves (387166551, 672623985);
//   * **asleep** (the scales in 49108731 and 245558131): from leaf fall until
//     it flowers each of those buds is shut in its one dark scale.
//
// **Through the year**, from the months recorded for it (flowering March to
// April; no fruit months, nothing held), by woodyYear: silver buds in its
// first month of flower; in its last the catkins open, two in three of them,
// among silver ones; the month after, a female carries green seed heads
// among the young leaves, and a male carries nothing; in full leaf neither
// carries anything; and from leaf fall the buds are asleep on the bare
// twigs. "Progressively" is two states on one twig in one month: the view
// has twelve pictures a year.
//
// Estimates, stated (P9): how many buds a quarter metre of twig carries (8
// to 10; nine or ten on some 30 cm in 49108731), the share open in the last
// month of flower, that a catkin opens from its foot toward its tip, how
// many stamens and flasks a catkin holds (far fewer are drawn than it has),
// how many catkins of a twig set seed, a sleeping bud's size (no photograph
// here shows one shut), the share of the shrub's twig ends that carry a twig
// of catkins, an even share of male and female plants, and every colour,
// read off the photographs by eye and by the owner's clicks (a white clicked
// in shade is a grey: the buds are silver-white). The catalogue's flower
// colour is not changed. Three things are drawn otherwise than they are,
// each for a reason given where it is done: in seed, the heads stand along
// the foot of a leafy shoot and their own twig is left out (build); asleep,
// only the buds of a twig's last decimetre are drawn (build); and the white
// cotton the seed cases let go is not drawn at all. Nothing records a
// plant's sex, and nothing is added to record it.
//
// **The kin** (V4.62) are rows of KINDS, each with both sexes: every number
// that differs is in the table, and a shape the Pussy Willow has not is a
// small branch a row switches on (`sprays`, `hung`, `late`). Nothing of the
// Pussy Willow's is touched by them.
//
// **Bebb's Willow**, *Salix bebbiana*. The owner: *"It's mostly the way the satkin/flowers sit on the branches that is wrong."*
// They come with the leaves, one at each bud of last year's wine-red twig, 13 to 22 mm apart and out every way, each on a stalk of
// its own with two to four small folded leaves and the bud's one dark scale kept at its foot:
//   * a male's (510637765): three centimetres of cream threads, 6 to 8 mm long with a small yellow anther on each, round a
//     yellow-green core; among them ones still shut, a studded yellow-green finger with a silky end. (Asked for as "small and
//     yellow": the photograph's is neither);
//   * a female's (672623335): up to six centimetres by nearly three, forty to sixty flasks, each a small belly on a thread of a
//     stalk and drawn out into a long thin beak, so loose that the axis shows between them;
//   * in seed (79354690, 44476295, 303664635): half of a twig's have opened, each a white mass of silk two to three centimetres
//     across, uneven, its hairs standing off its edge, with the empty cases curled back and tan-gold on it; the rest still green;
//   * asleep (258743871): orange buds pressed to a red twig.
//
// **The Basket Willow**, *Salix petiolaris*:
//   * a female's (500300175, 499068095): 15 to 24 mm of close yellow-green flasks, each fat at its foot with a pale beak, on a
//     stalk of 3 to 5 mm with three or four narrow leaves, turn about along a straight shining red-brown twig;
//   * in seed (507066984, 663620816): plump yellow-green flasks standing out every way, a star nearly as wide as it is long;
//   * its male is an ESTIMATE: no photograph here shows one. It has the female's size and place, and the others' threads.
//
// **The Sandbar Willow**, *Salix interior*, which flowers after its leaves: one catkin at the end of each side shoot of three to
// seven narrow leaves, every 2 to 4 cm along a tan to orange-brown twig:
//   * a male's (671070540): bright yellow, 24 to 36 mm by 9, its threads short; among them young ones still shut, close-beaded;
//   * a female's (136871189): a plump green cone 26 to 38 mm by 9, cobbled like a cob with the backs of her close-set flasks and
//     paler than her leaves; in seed (294746378) a loose green string of 3 to 6 cm, some of them opened to tan-gold curls
//     (359389568) with a few white hairs;
//   * April is recorded for it as well as May. No photograph shows a catkin on its bare twigs, so in April its buds are still shut
//     (`late`).
//
// **The Balsam Poplar**, *Populus balsamifera*. The owner: *"The flowers are maybe more like catkins that come from buds."* One to
// three hang out of each fat red-brown bud of the bare twig, its shining scales standing off round them and now and then the leaf
// bud, gold-green, still shut among them:
//   * a male's (652100112): 5 to 7 cm by 12 to 15 mm, in tiers of flowers 4 to 5 mm apart, each flower a comb of anthers of one
//     colour: gold at its foot, gold and wine-red mixed, then wine-red darkening to its tip, where the change comes sooner on one
//     than on the next; the pale axis shows between some, and sooty threads of the bracts stand out of them. In its second month a
//     few hang on, lengthened, thinned and tan;
//   * a female's in flower is an ESTIMATE: no photograph here shows one. It is the string below at half its length, small green
//     beads with a pale tip;
//   * in seed (75980996, 385798827): strings of 10 to 15 cm from the ends of the short shoots, among the leaves: egg-shaped green
//     seed cases, close, in five ranks, each drawn out to a small brown point.
//
// **The two cottonwoods and the Peach-leaved Willow** (V5.17), rows on the two above:
//   * the Plains Cottonwood, *Populus deltoides*, whose male's hang 8 to 10 cm, crimson from foot to tip, in clumps on a yellow-green
//     axis (490868061, 490431215), and whose female's are strings of 12 to 18 cm of fat green beads (39325100): by June some have
//     split into three curled valves and let go their **cotton** (277990827, 383589775). Her flower is the poplar's estimate;
//   * the Narrowleaf Cottonwood, *P. angustifolia*: a female's 4 to 5 cm and yellow-green among the new leaves (273820598), then hung
//     strings of small round capsules (398627915). Its male is an ESTIMATE, the poplar's made smaller;
//   * the Peach-leaved Willow, *Salix amygdaloides*: a male's 4 to 7 cm, pale yellow, loose, one at the end of each leafy side shoot
//     (637615164, 509363097, 509362732). Its female, and hers in seed, are ESTIMATES: the Sandbar Willow's at this one's length.
//
// **The Short-capsuled Willow**, *Salix brachycarpa* (V5.19), the Basket Willow's row made short and woolly: hers a stub of a star,
// 10 to 14 mm, of plump white-felted cases close among the leaves (301972367, 407179734), standing out every way, cream to pinkish
// tan as they ripen and a few of them split (426627197, 430159382, 742859902); his small, round and yellow (512702872).
//
// Estimates in the kin's rows, besides those they share with the Pussy
// Willow's: how many of a twig's catkins are still shut and how many have
// opened in seed, how large a sleeping bud of the Basket's, the Sandbar's and
// the poplar's is, what is left on a male poplar in its second month, and the
// share of a poplar's leafy shoots that carry a string of seed: one in five is
// asked for, and the 900 parts a plant may carry come to about one in twelve.

(function () {
  // What differs between the willows, each read off its own photographs.
  // len, wid: the box
  // the part is built in. wood: the part's own twig, its radius at its foot
  // and at its tip; red: by variant, how far from yellow-brown to red-brown
  // it is. nodes: catkins along it, by variant, from `from` to `to` of its
  // length, each `turn` radians round it from the last. bud: a silver bud's
  // length and radius; cup: the share of it its scale covers; hairs: the hairs
  // standing off it (the nearest only). lean: by stage, radians a catkin
  // stands off the twig. open: by variant, the share of a twig's catkins open
  // in its last month of flower. male, female: an open catkin's shortest and
  // longest; core: its radius without its stamens or flasks; stamens, stamen:
  // how many are drawn and how long; pistils, pistil: the same of a female's
  // flasks in flower. heads: by variant, how many of a twig's catkins set
  // seed; span: the share of the twig's length they stand along; head: a seed
  // head's shortest and longest; flasks, flask: its seed cases, and one's
  // length and radius; stalk: its own stalk. rest: a bud asleep in winter, its
  // length and radius; tips: the share of the twig's length, from its tip,
  // that is drawn then (build, below). frame: by stage, how far from the twig
  // the part's picture reaches at the least (framed, below). sit: by stage,
  // the share of the shrub's twig ends that carry one, how many at the most,
  // and how far back from the twig's end its foot is, in its own lengths (1
  // lays it along the twig, ending where the twig ends; more, and it starts
  // where the twig starts). ends: by stage, the share of the shoots in a crown's
  // picture of a whole branch end that carry one (22k-woodyparts.js woodyWorn).
  //
  // What a kin's row has besides (`kin`). spread: a tree's catkins stand all
  // over its crown, not on its outermost ends alone (22k-woodyparts.js). rod:
  // the radius of its own twig in leaf, at its foot and its tip, and how far
  // it bows; end: how far along the box that twig goes, where its last catkins
  // reach past it. foot: the leafy stalk under a catkin: its shortest and
  // longest, how many leaves, a leaf's shortest, longest and width, how it is
  // folded, how far it stands off, and the bud's scale (`ends`: how many young
  // leaves the twig ends in, and how broad beside these; `tone`: a felted
  // leaf's own tint, as LEAF_TINTS is the crown's). sprays: by stage and
  // kind, the catkins that come with the leaves. off: radians one stands off
  // the twig, turned to the sky's side by `lift`; len: its shortest and
  // longest; bend: up as it goes, or (below 0) over with its weight. A male's:
  // core, threads, light, thread: its core's radius, how many threads are
  // drawn singly, in full and lighter, and how long; sweep: how far they stand
  // off, at its foot and its tip; shut: by variant, how many of a twig's are
  // not open, and young: such a one's length and radius (`plain`: with no silk
  // left at its tip). A female's: axis, its radius (`cobbled`: close-set, on a
  // knobbly core); pods, light: seed cases on the longest, in full and
  // lighter; pod: one's length and radius, belly: how far along it is widest,
  // stem: its own stalk; taper: how much smaller they are at the tip; burst:
  // by variant, how many of a twig's have opened, cotton, tuft: the silk in
  // those, how many tufts and how long, or fluff: how far out a mass of it
  // lies (and tuft, how far its hairs stand off that); full: in the colours of
  // `ripe`. late: its buds are still shut in the first month recorded for its
  // flowers. hung: by stage and kind, a poplar's, which hang. each: by bud,
  // how many; len; and a male's rad (out to its anthers), tier (from one ring
  // of flowers to the next), gaps (the share of them gone) and wine (from
  // gold, 0, to wine-red, 1, at its foot and its tip), or a female's beads,
  // bead and sweep, stalk (a case's own) and cotton (the share of her cases
  // that have split, their silk hanging out). rise: how far above level the
  // twig of each build climbs, radians (hung, below). tipBud: the bud at the
  // twig's end, and how wide its scales are once open (8.5 mm). year: a row's
  // own word for a stage of its year.
  const KINDS = {
    'salix discolor': {
      len: 0.25, wid: 0.25, tips: 0.4, frame: { rest: 0.03, bud: 0.125, flower: 0.125 },
      wood: [0.0016, 0.001], red: [0.15, 0.6, 0.35], nodes: [9, 8, 10], from: 0.05, to: 0.92, turn: 2.5133,
      rest: [0.008, 0.0021], bud: [0.0145, 0.0036], cup: 0.3, hairs: 30, lean: { bud: 0.4, flower: 0.95, green: 1.2 },
      open: [0.67, 0.75, 0.6], male: [0.024, 0.036], female: [0.026, 0.04], core: 0.0034,
      stamens: 110, stamen: 0.0062, pistils: 90, pistil: 0.003,
      heads: [5, 4, 5], span: 0.58, head: [0.042, 0.056], flasks: 76, flask: [0.0095, 0.0017], stalk: 0.005,
      sit: { rest: [0.95, 900, 0.4], bud: [0.95, 900, 1], flower: [0.95, 900, 1], green: [0.4, 700, 9] }, ends: { bud: 0.9, flower: 0.9, green: 0.4 },
      twigA: '#8f785c', twigB: '#775b4b', scale: '#231712', rim: '#4a2c1e', furFoot: '#96949a', silver: '#e6e6ea',
      filament: '#f2ecc6', anther: '#ecc92e', spent: '#d9cfa6', ovary: '#a6b98a', stigma: '#d2dba2', tip: '#2a231c',
      green: '#8aa544', greenFoot: '#b9c77a', beak: '#6a7d28', wool: '#a9b98a', rachis: '#8a9a5a', bract: '#8fa544',
    },
    'salix bebbiana': {
      kin: true, len: 0.2, wid: 0.17, spread: 1, tips: 1, frame: { rest: 0.03, bud: 0.085 },
      wood: [0.0015, 0.0009], red: [0.5, 1, 0.75], nodes: [10, 9, 10], from: 0.05, to: 0.93, turn: 2.5133,
      rest: [0.0058, 0.0016], bud: [0.0095, 0.0027], cup: 0.36, hairs: 22, lean: { bud: 0.45 },
      rod: [0.0010, 0.0005, 0.09],
      foot: { stalk: [0.004, 0.006], leaves: [2, 4], leaf: [0.009, 0.014, 0.0062], fold: 0.9, off: 0.95, scale: [0.0055, 0.0034] },
      sprays: {
        flower: {
          male: { off: 1.0, lift: 0.25, len: [0.026, 0.036], bend: -0.1, core: 0.0034, threads: 130, light: 26, thread: 0.0084, sweep: [1.15, 0.5],
                  shut: [2, 1, 2], young: [0.016, 0.0036] },
          female: { off: 1.05, lift: 0.2, len: [0.026, 0.06], bend: -0.25, axis: 0.0010, pods: 78, light: 46, pod: [0.0104, 0.00092],
                    belly: 0.25, stem: 0.0034, sweep: [1.3, 0.65], taper: 0.4 },
        },
        green: {
          female: { off: 1.05, lift: 0.1, len: [0.026, 0.054], bend: -0.4, axis: 0.0010, pods: 57, light: 38, pod: [0.0106, 0.00104],
                    belly: 0.25, stem: 0.0034, sweep: [1.35, 0.75], taper: 0.4, burst: [5, 4, 5], fluff: 0.0062, tuft: 0.0085 },
        },
      },
      sit: { rest: [0.95, 900, 1], bud: [0.95, 900, 1], flower: [0.3, 900, 0.9], green: [0.2, 800, 0.9] }, ends: { bud: 0.8, flower: 0.5, green: 0.35 },
      twigA: '#7a3029', twigB: '#54201f', scale: '#5a2415', rim: '#a4532a', furFoot: '#8f8d92', silver: '#dcdce0',
      stem: '#5e2a2a', husk: '#4a1d19', stalk: '#a3b45a', body: '#bfc454', dots: '#767a30', filament: '#f3f2c6', anther: '#e2c134',
      spent: '#8a6a2c', young: '#a5a53a', knob: '#c6c552', ovary: '#86a23c', green: '#a6bc36', beak: '#bdb84e', rachis: '#93a648',
      tan: '#dcb36d', tanDeep: '#b7844a', cotton: '#f4f1ea',
    },
    'salix petiolaris': {
      kin: true, len: 0.22, wid: 0.12, tips: 0.6, frame: { rest: 0.03, bud: 0.06 },
      wood: [0.0014, 0.0008], red: [0.4, 0.9, 0.65], nodes: [12, 11, 12], from: 0.03, to: 0.95, turn: 2.5133,
      rest: [0.0052, 0.0014], bud: [0.0085, 0.0025], cup: 0.36, hairs: 20, lean: { bud: 0.35 },
      rod: [0.0008, 0.0004, 0.10],
      foot: { stalk: [0.003, 0.005], leaves: [3, 4], leaf: [0.010, 0.018, 0.0042], fold: 0.7, off: 0.85, scale: [0.0048, 0.003] },
      sprays: {
        flower: {
          male: { off: 0.9, lift: 0.2, len: [0.018, 0.025], bend: 0, core: 0.0023, threads: 84, light: 13, thread: 0.0052, sweep: [1.15, 0.55],
                  shut: [2, 1, 2], young: [0.012, 0.0027] },
          female: { off: 0.9, lift: 0.2, len: [0.016, 0.024], bend: 0, axis: 0.0015, pods: 58, light: 30, pod: [0.0058, 0.00118],
                    belly: 0.27, stem: 0.0006, sweep: [1.1, 0.45], taper: 0.3 },
        },
        fruit: {
          female: { full: true, off: 1.0, lift: 0.1, len: [0.010, 0.015], bend: -0.1, axis: 0.0009, pods: 24, light: 17, pod: [0.0084, 0.00115],
                    belly: 0.3, stem: 0.0013, sweep: [1.75, 0.25], taper: 0.1 },
        },
      },
      sit: { rest: [0.95, 900, 0.6], bud: [0.95, 900, 1], flower: [0.4, 900, 0.62], fruit: [0.3, 900, 0.62] }, ends: { bud: 0.8, flower: 0.5, fruit: 0.4 },
      twigA: '#a54b2c', twigB: '#7a3420', scale: '#3a1c12', rim: '#7a3f22', furFoot: '#909098', silver: '#dfe0e4',
      stem: '#8c3d25', husk: '#3a2016', stalk: '#a6b465', body: '#cdd06c', dots: '#5a5a30', filament: '#f3edb2', anther: '#ead02c',
      spent: '#8f6c2e', young: '#a9a646', knob: '#cbc65c', ovary: '#8fac50', green: '#b5c872', beak: '#d8e0a2', rachis: '#8fa35a',
      ripe: { ovary: '#95a648', green: '#b6c653', beak: '#d3d880', rachis: '#94a04e' },
    },
    'salix interior': {
      kin: true, late: true, len: 0.25, wid: 0.18, end: 0.88, tips: 0.45, frame: { rest: 0.03, bud: 0.05 },
      wood: [0.0013, 0.0008], red: [0.1, 0.7, 0.4], nodes: [8, 7, 8], from: 0.04, to: 0.95, turn: 2.5133,
      rest: [0.0044, 0.0012], bud: [0.0062, 0.0017], cup: 0.86, hairs: 0, lean: { bud: 0.3 },
      rod: [0.0012, 0.0007, 0.10],
      foot: { stalk: [0.012, 0.027], leaves: [4, 6], leaf: [0.018, 0.036, 0.0046], fold: 0.45, off: 0.8 },
      sprays: {
        flower: {
          male: { off: 0.75, lift: 0.35, len: [0.024, 0.036], bend: 0.05, core: 0.0024, threads: 150, light: 34, thread: 0.0032, sweep: [1.3, 0.9],
                  shut: [3, 2, 3], young: [0.012, 0.0022], plain: true },
          female: { off: 0.75, lift: 0.35, len: [0.026, 0.038], bend: 0.05, axis: 0.0046, cobbled: [14, 19] },
        },
        fruit: {
          female: { full: true, off: 0.8, lift: 0.15, len: [0.034, 0.058], bend: -0.25, axis: 0.0008, pods: 50, light: 30, pod: [0.0072, 0.00095],
                    belly: 0.32, stem: 0.0011, sweep: [0.85, 0.5], taper: 0.3, burst: [2, 1, 2], cotton: 3, tuft: 0.008 },
        },
      },
      sit: { rest: [0.95, 900, 0.45], bud: [0.95, 900, 0.45], flower: [0.4, 900, 0.58], fruit: [0.3, 900, 0.58] }, ends: { flower: 0.5, fruit: 0.4 },
      twigA: '#a8937a', twigB: '#9c5f36', scale: '#8a5230', rim: '#b9804a', furFoot: '#a8a59a', silver: '#d9d6c8',
      stem: '#a5683f', stalk: '#9db06a', body: '#d2ca2c', dots: '#8a8420', filament: '#efe570', anther: '#e6cf22',
      spent: '#b08a2a', young: '#b7bb3a', knob: '#d3cf4a', ovary: '#86a63e', green: '#b0ca54', beak: '#cfe07c', rachis: '#7f9a48',
      ripe: { ovary: '#7f9c4a', green: '#9cb65c', beak: '#c0c67a', rachis: '#7d9250' },
      tan: '#c99a5a', tanDeep: '#a8763a', cotton: '#f1eee6',
    },
    'populus balsamifera': {
      kin: true, len: 0.32, wid: 0.2, spread: 1, variants: 10, rise: [-0.75, -0.2, 0.3, 0.75, 1.2], tips: 1, frame: { rest: 0.05 },
      wood: [0.0027, 0.0019], red: [0.2, 0.6, 0.4], nodes: [4, 4, 4], from: 0.14, to: 1.0, turn: 2.5133,
      rest: [0.017, 0.0031], tipBud: [0.022, 0.0036], lean: { bud: 0.5 },
      hung: {
        flower: {
          male: { each: [3, 2, 1, 2], len: [0.05, 0.07], rad: 0.0069, tier: 0.0048, gaps: 0.1, wine: [0.12, 1.0] },
          female: { each: [3, 2, 3, 2], len: [0.036, 0.055], beads: 50, bead: [0.0040, 0.0014], sweep: 1.3 },
        },
        late: {
          male: { each: [1, 2, 1], len: [0.07, 0.09], rad: 0.0058, tier: 0.0040, gaps: 0.3, wine: [0.0, 0.4] },
          female: { each: [2, 3, 2], len: [0.065, 0.095], beads: 62, bead: [0.0060, 0.0026], sweep: 1.35 },
        },
        green: { female: { each: [2, 3, 2], len: [0.1, 0.15], beads: 70, bead: [0.0092, 0.0036], sweep: 1.35 } },
      },
      year: { bud: 'flower', flower: 'late' },
      sit: { rest: [0.95, 900, 1], bud: [0.95, 900, 1], flower: [0.95, 900, 1], late: [0.2, 900, 0], green: [0.2, 900, 0] }, ends: { bud: 0.6, flower: 0.6, late: 0.3, green: 0.3 },
      twigA: '#aaa198', twigB: '#8d8176', scale: '#3a0f12', rim: '#7a2c1c', gold: '#e9ba4c', wine: '#8a2239', flush: '#c65a6c', soot: '#3a1a1c',
      axis: '#c3c68c', budTip: '#a9a43c', ovary: '#76a040', bead: '#93b552', stigma: '#cfcf86', green: '#53892f', beak: '#7a5a2c', spentGold: '#c79a52',
    },
  };
  // The kit's small shapes, written into this pen's coloured body.
  const kite = (B, ...a) => handKite(B.pig, ...a), sliver = (B, ...a) => handSliver(B.pig, ...a);
  const pod = (B, ...a) => handPod(B.pig, ...a), frill = (B, ...a) => handFrill(B.pig, ...a);
  // The Narrow-leaf Willow (V5.16): the Sandbar Willow's catkins, for the two were one species until lately, on its own greyer
  // twigs, silver at their buds in winter (357216792); yellow, in twos and threes at the ends of leafy shoots (377462831, 36452549, 110211684; in seed 117732926).
  KINDS['salix exigua'] = { ...KINDS['salix interior'], twigA: '#a29479', twigB: '#80655c' };
  // The cottonwoods and the Peach-leaved Willow (V5.17).
  const BALSAM = KINDS['populus balsamifera'], SANDBAR = KINDS['salix interior'];
  KINDS['populus deltoides'] = { ...BALSAM, wood: [0.0030, 0.0022], rest: [0.0155, 0.0032], tipBud: [0.019, 0.0038, 0.0066],
    hung: {
      flower: { male: { each: [2, 1, 2, 1], len: [0.075, 0.105], rad: 0.0075, tier: 0.0052, gaps: 0.14, wine: [0.8, 1.0] },
                female: { each: [2, 1, 2, 2], len: [0.05, 0.075], beads: 44, bead: [0.0046, 0.0018], sweep: 1.3 } },
      late: { male: { each: [1, 2, 1], len: [0.09, 0.12], rad: 0.0058, tier: 0.0048, gaps: 0.42, wine: [0.3, 0.6] },
              female: { each: [2, 1, 2], len: [0.085, 0.12], beads: 32, bead: [0.0076, 0.0030], stalk: 0.0032, sweep: 1.3 } },
      green: { female: { each: [1, 2, 1], len: [0.12, 0.18], beads: 28, bead: [0.0112, 0.0043], stalk: 0.0062, sweep: 1.25, cotton: 0.42 } },
    },
    twigA: '#9b927f', twigB: '#8a806c', scale: '#3b2818', rim: '#6a4c2c', wine: '#8e1f2f', flush: '#c4485a', axis: '#c5c878', budTip: '#8d8a48',
    ovary: '#9cb96c', bead: '#a3bc68', green: '#88ac58', beak: '#a08a52', tan: '#b3b478', tanDeep: '#8c8a4e', cotton: '#f6f3ea' };
  KINDS['populus angustifolia'] = { ...BALSAM, len: 0.28, wood: [0.0021, 0.0015], rest: [0.0125, 0.0025], tipBud: [0.0155, 0.0030, 0.0054],
    hung: {
      flower: { male: { each: [2, 1, 2, 1], len: [0.035, 0.05], rad: 0.0058, tier: 0.0043, gaps: 0.12, wine: [0.5, 1.0] },
                female: { each: [2, 1, 2, 2], len: [0.035, 0.05], beads: 44, bead: [0.0036, 0.0013], sweep: 1.3 } },
      late: { male: { each: [1, 1, 2], len: [0.045, 0.06], rad: 0.0048, tier: 0.0040, gaps: 0.36, wine: [0.1, 0.45] },
              female: { each: [2, 1, 2], len: [0.055, 0.075], beads: 38, bead: [0.0052, 0.0021], stalk: 0.0016, sweep: 1.35 } },
      green: { female: { each: [2, 1, 2], len: [0.08, 0.115], beads: 30, bead: [0.0070, 0.0031], stalk: 0.0028, sweep: 1.3 } },
    },
    twigA: '#bdb3a4', twigB: '#a3988a', scale: '#3a1b17', rim: '#6b3529', axis: '#c8ca86', budTip: '#8d7a40', ovary: '#a3bb62', bead: '#aec468', green: '#8fb258', beak: '#a59a5c' };
  KINDS['salix amygdaloides'] = { ...SANDBAR, len: 0.24, wid: 0.2, end: 0.8, wood: [0.0013, 0.0008], rest: [0.0046, 0.0015], bud: [0.0062, 0.0019],
    foot: { stalk: [0.014, 0.028], leaves: [4, 6], leaf: [0.016, 0.032, 0.0066], ends: [5, 0.95], fold: 0.5, off: 0.85 },
    sprays: {
      flower: { male: { ...SANDBAR.sprays.flower.male, off: 0.85, len: [0.04, 0.064], bend: -0.15, core: 0.0021, threads: 170, light: 36, thread: 0.0050, sweep: [1.4, 1.0], shut: [1, 0, 1], young: [0.022, 0.0024] },
                female: { off: 0.85, lift: 0.3, len: [0.035, 0.055], bend: -0.1, axis: 0.0011, pods: 70, light: 40, pod: [0.0052, 0.00095], belly: 0.3, stem: 0.0016, sweep: [1.15, 0.6], taper: 0.3 } },
      green: { female: { full: true, off: 0.9, lift: 0.1, len: [0.045, 0.075], bend: -0.35, axis: 0.0010, pods: 58, light: 36, pod: [0.0062, 0.00125], belly: 0.32, stem: 0.0021, sweep: [1.2, 0.7], taper: 0.3, burst: [1, 2, 1], cotton: 4, tuft: 0.009 } },
    },
    sit: { rest: [0.95, 900, 0.45], bud: [0.95, 900, 0.45], flower: [0.4, 900, 0.6], green: [0.3, 800, 0.6] }, ends: { flower: 0.5, green: 0.35 },
    twigA: '#b8944f', twigB: '#a06a36', stem: '#a87a44', stalk: '#a9b562', body: '#d3d692', dots: '#a8ab62', filament: '#f2e994', anther: '#ead04a', young: '#b9bf52', knob: '#d6d566',
    tan: '#c2ab7c', tanDeep: '#97805a' };
  // The Laurel-leaf Willow (V5.46, F588): thick catkins on leafy stalks among the grown leaves, his a gold brush (664268406, 289200960), hers hung all summer as strings
  // of green flasks a centimetre long (147455399, 92384520, 709179725 beside a hand); split in fall, and their cotton held on the bare twigs till spring (583857175, 166951652, 112335024).
  const PEACH = KINDS['salix amygdaloides'], LAUREL = { full: true, off: 1.2, lift: -0.25, bend: -0.9, axis: 0.0012, belly: 0.3, taper: 0.3 };
  KINDS['salix pentandra'] = { ...PEACH, len: 0.24, wid: 0.26, nodes: [5, 4, 5], wood: [0.0017, 0.0011], rest: [0.0056, 0.0019], year: { bud: 'flower' },
    foot: { stalk: [0.016, 0.03], leaves: [3, 4], leaf: [0.03, 0.05, 0.019], ends: [4, 1.0], fold: 0.4, off: 0.95 },
    sprays: { flower: { male: { ...PEACH.sprays.flower.male, off: 1.1, lift: 0.1, bend: -0.5, len: [0.038, 0.055], core: 0.0030, threads: 230, light: 44, thread: 0.0066, shut: [0, 0, 0] }, female: { ...LAUREL, full: false, len: [0.034, 0.05], pods: 64, light: 36, pod: [0.0066, 0.0011], stem: 0.0012, sweep: [1.0, 0.5] } },
      fruit: { female: { ...LAUREL, len: [0.048, 0.07], axis: 0.0020, pods: 78, light: 40, pod: [0.0106, 0.0021], stem: 0.0014, sweep: [1.05, 0.5] } },
      held: { female: { ...LAUREL, bare: true, len: [0.042, 0.056], pods: 20, light: 8, pod: [0.0074, 0.0016], stem: 0.001, sweep: [1.2, 0.7], burst: [9, 9, 9], fluff: 0.0098, tuft: 0.0055 } } },
    sit: { rest: [0.95, 900, 0.45], bud: [0.95, 900, 0.45], flower: [0.45, 900, 0.3], fruit: [0.4, 900, 0.2], held: [0.36, 900, 0.3] }, ends: { flower: 0.65, fruit: 0.55, held: 0.34 },
    twigA: '#7c5238', twigB: '#54382b', scale: '#4a3022', rim: '#8a6236', stem: '#8a6a3c', stalk: '#aeb060', body: '#dfc94c', dots: '#a7943a', filament: '#eedd78', anther: '#e3b92c', ovary: '#8ea347', green: '#b2bc56', beak: '#d3d08a', rachis: '#a2ad58',
    ripe: { ovary: '#8b9c40', green: '#aeb650', beak: '#d6d28c', rachis: '#a4a854' }, tan: '#b48a5c', tanDeep: '#7c5b40', cotton: '#dfd6c8' };
  const BASKET = KINDS['salix petiolaris'];
  KINDS['salix brachycarpa'] = { ...BASKET, len: 0.17, wid: 0.1, end: 0.86, frame: { rest: 0.03 }, year: { bud: 'flower' }, nodes: [8, 7, 9], rest: [0.0042, 0.0014], bud: [0.0056, 0.0020], cup: 0.86, hairs: 0,
    foot: { stalk: [0.001, 0.003], leaves: [3, 4], leaf: [0.010, 0.017, 0.0060], ends: [6, 0.78], fold: 0.6, off: 0.9, scale: [0.0042, 0.0028], tone: [1.45, 1.15, 2.2] },
    sprays: {
      flower: { male: { off: 0.8, lift: 0.25, len: [0.008, 0.013], bend: 0, core: 0.0024, threads: 66, light: 14, thread: 0.0042, sweep: [1.2, 0.5], shut: [2, 1, 2], young: [0.007, 0.0027] },
                female: { off: 0.8, lift: 0.25, len: [0.009, 0.014], bend: 0, axis: 0.0014, pods: 30, light: 20, pod: [0.0054, 0.00145], belly: 0.36, stem: 0.0002, sweep: [1.45, 0.3], taper: 0.2 } },
      fruit: { female: { full: true, off: 0.85, lift: 0.2, len: [0.010, 0.016], bend: 0, axis: 0.0014, pods: 28, light: 20, pod: [0.0064, 0.0016], belly: 0.36, stem: 0.0003, sweep: [1.6, 0.25], taper: 0.15, burst: [1, 2, 1] } },
    },
    sit: { rest: [0.95, 900, 0.6], bud: [0.95, 900, 1], flower: [0.45, 900, 0.62], fruit: [0.4, 900, 0.62] }, ends: { bud: 0.8, flower: 0.5, fruit: 0.45 },
    twigA: '#86695a', twigB: '#6b5449', scale: '#523a30', rim: '#84604e', silver: '#cfc6b4', stem: '#785c4e', stalk: '#a9b28c', body: '#cfcf9a', filament: '#f1ecc6', anther: '#dcc84c',
    young: '#aeb07a', knob: '#cfcb96', ovary: '#dcdfc6', green: '#e8ead6', beak: '#c6cf9e', rachis: '#b3bb96',
    ripe: { ovary: '#dcc6aa', green: '#e6d5bc', beak: '#c9a48a', rachis: '#b8a083' }, tan: '#dfc8ad', tanDeep: '#bb9d80' };
  let T = KINDS['salix discolor'];             // the kind being built
  let Y0 = 0;                                  // how far along the twig the part's own foot is, metres (build)
  // What a plant carries the month after its flowering, by its kind: a
  // female's catkins have set seed, a male's have dropped.
  const AFTER = { female: 'green' };
  // And in the fruit months a kin has recorded for it; and the stages in which
  // a poplar's catkins hang from a twig of the part's own, before its leaves.
  const SEEDS = { female: 'fruit' }, HELD = { female: 1 }, UPON = { flower: 1 };

  function colours() {
    if (!T.C) {
      const read = (from, to) => { for (const name in from) if (typeof from[name] === 'string') to[name] = handRgb(from[name]); return to; };
      T.C = read(T, {});
      T.D = T.ripe ? read(T.ripe, Object.assign({}, T.C)) : T.C;       // the same, of its seed cases once they are full
    }
    return T.C;
  }

  // Where each bud of the twig is, the same for every stage and both builds
  // (the picture across a yard is of the full one, and the lighter one stands
  // in its place): how far along, which way round, and three numbers of its
  // own that the stages read (which open first, how long, how it stands).
  function layout(o) {
    const rnd = o.rnd, n = Math.max(2, Math.round(T.nodes[o.v % 3] * o.H / T.len)), spin = rnd() * 6.283, out = [];
    for (let j = 0; j < n; j++) {
      out.push({ k: T.from + (T.to - T.from) * (j + 0.2 + 0.6 * rnd()) / n, az: spin + j * T.turn + (rnd() - 0.5) * 0.5,
                 a: rnd(), b: rnd(), c: rnd(), seed: 1 + Math.floor(rnd() * 1e6) });
    }
    // Its place among them by `a`: the first so many open.
    for (const nd of out) nd.rank = out.filter((q) => q.a < nd.a).length;
    return out;
  }

  // A catkin's foot on the twig's bark, `k` of the way along it and `az`
  // round it, the way out from the twig there (`lift` turns it toward the
  // sky's side, +z), and its own axis, `lean` radians off the twig.
  function seat(k, az, L, lean, lift) {
    const rr = T.wood[0] + (T.wood[1] - T.wood[0]) * k;
    const r = _hdUnit([Math.sin(az), 0, Math.cos(az) + (lift || 0)]);
    return { at: [r[0] * rr, k * L - Y0, r[2] * rr], r: r,
             t: _hdUnit([r[0] * Math.sin(lean), Math.cos(lean), r[2] * Math.sin(lean)]) };
  }

  // The twig itself, from Y0 to `L` of it: straight, as the body's own twig
  // under it is, thinner toward its tip, and the small leaf buds of its last
  // centimetres.
  function wood(B, o, L) {
    const C = colours(), col = handMix(C.twigA, C.twigB, T.red[o.v % 3]), along = (k) => (Y0 + k * (L - Y0)) / L;
    handTube(B.pig, handPath([0, 0, 0], [0, 1, 0], [0, 1, 0], L - Y0, B.n(5, 1), 1),
             (k) => T.wood[0] + (T.wood[1] - T.wood[0]) * along(k), B.n(6, 3),
             (k) => handLit(handMix(col, C.twigB, 0.35 * along(k)), 0.08), 1.5);
    if (!B.whole()) return;
    for (let i = 0; i < 3; i++) {
      const s = i < 2 ? seat(0.945 + 0.03 * i, 1.3 + i * T.turn, L, 0.3, 0) : { at: [0, L - Y0 - 0.0004, 0], t: [0, 1, 0] };
      if (T.tipBud && i === 2) asleep(B, s.at, s.t, T.tipBud[0], T.tipBud[1]);
      else handLathe(B.pig, s.at, s.t, handEgg(0.0034, 0.0009, 3, 0.7, 0.8), 5, (k) => handLit(handMix(C.twigB, C.rim, k), 0.08));
    }
  }

  // How wide a catkin `rad` at its widest is, `v` of the way along it: an
  // egg, widest nearer its foot (handEgg's own rule, for what sits ON it).
  const girth = (rad, v, skew, p) => rad * Math.pow(Math.sin(Math.PI * Math.pow(v, skew)), p);

  // A catkin in bud: the silver oval, the dark scale it has come out of as a
  // cup round its foot, and (the nearest only) its fur standing off its edge.
  function pussy(B, at, ax, len, rad, seed) {
    const C = colours();
    handLathe(B.pig, at, ax, handEgg(len, rad, B.n(7, 3), 0.75, 0.62), B.n(8, 5),
              (k, a) => handLit(_hdMul(handMix(C.furFoot, C.silver, Math.min(1, 0.1 + 1.35 * k)), 0.965 + 0.035 * Math.sin(a * 7)), 0.45));
    const cup = [];
    for (const v of (B.whole() ? [0, 0.08, 0.2, T.cup] : [0.02, T.cup])) cup.push([len * v - 0.0003, girth(rad, v, 0.75, 0.62) + 0.00015]);
    handLathe(B.pig, at, ax, cup, B.n(8, 5), (k) => handLit(handMix(C.scale, C.rim, k * k), 0.05));
    if (!B.whole()) return;
    const rnd = mulberry32(seed);
    for (let i = 0; i < T.hairs; i++) {
      const v = T.cup + (0.96 - T.cup) * (i + rnd()) / T.hairs, f = handRing(ax, i * 2.39996 + rnd(), 0.45);
      handSheet(B.pig, _hdAdd(at, _hdAdd(_hdMul(ax, len * v), _hdMul(f.r, girth(rad, v, 0.75, 0.62) * 0.9))), f.t, _hdCross(ax, f.r),
                { len: 0.0012 + 0.0007 * rnd(), wid: 0.0004, rows: 1, cols: 1, profile: (x) => 1 - 0.85 * x,
                  col: () => handLit(C.silver, 0.85) });
    }
  }

  // A bud asleep on the bare twig, from leaf fall until it flowers: one dark
  // scale, close against the twig.
  function asleep(B, at, ax, len, rad) {
    const C = colours();
    handLathe(B.pig, at, ax, handEgg(len, rad, B.n(4, 2), 0.7, 0.75), B.n(6, 4),
              (k) => handLit(handMix(C.scale, C.rim, 0.2 + 0.8 * k), 0.05));
  }

  // An open catkin's outline for the lighter build, blunt at both ends: the
  // kit's egg in three rings comes to a point, and read as a small leaf.
  const blunt = (len, rad) => [[0, rad * 0.45], [len * 0.14, rad * 0.9], [len * 0.58, rad], [len * 0.9, rad * 0.66], [len, 0]];
  // And eight flat points standing off it, `long` each, from `col0` to `col1`
  // at their tips: enough for a brush's or a bristly cylinder's outline.
  function tuft(B, at, ax, len, rad, long, col0, col1, seed) {
    const rnd = mulberry32(seed);
    for (let i = 0; i < 8; i++) {
      const k = 0.12 + 0.8 * (i + rnd()) / 8, f = handRing(ax, i * 2.39996 + rnd(), 1.1);
      handSheet(B.pig, _hdAdd(at, _hdAdd(_hdMul(ax, len * k), _hdMul(f.r, rad * 0.8))), f.t, _hdCross(ax, f.r),
                { len: long, wid: long * 0.3, rows: 1, cols: 1, profile: (x) => 0.5 + 0.5 * x, col: (x) => handLit(handMix(col0, col1, x), 0.6) });
    }
  }

  // A male's catkin, `open` of it in flower from its foot: a puff of pale
  // threads with a yellow anther on each, round a core still silver at its
  // tip. A real one has some hundreds of stamens and the pen draws a hundred
  // or so, which alone were a bare brush you could see the core through
  // (and nothing like the lighter build beside it): so the crowd of them is
  // one pale body half a thread deep, mottled with the anthers' yellow, and
  // the drawn threads stand out of that. The lighter build is that body a
  // little fuller, in the colour the two make together.
  function staminate(B, at, ax, len, open, seed) {
    const C = colours(), rnd = mulberry32(seed), part = Math.min(1, open);
    const crowd = (k, a, deep) => handMix(C.filament, C.anther, deep + 0.2 * Math.sin(a * 5 + k * 23));
    if (!B.whole()) {
      handLathe(B.pig, at, ax, blunt(len * 1.04, T.core + T.stamen * 0.62), 6,
                (k, a) => handLit(k > open + 0.1 ? C.silver : crowd(k, a, 0.36), 0.6));
      tuft(B, at, ax, len * part, T.core + T.stamen * 0.62, T.stamen * 0.6, C.filament, C.anther, seed);
      return;
    }
    handLathe(B.pig, at, ax, handEgg(len, T.core, 6, 0.9, 0.55), 8, (k) => handLit(k > open ? C.silver : C.spent, 0.4));
    handLathe(B.pig, at, ax, blunt(len * part, T.core + T.stamen * 0.5), 8, (k, a) => handLit(crowd(k, a, 0.24), 0.6));
    const n = Math.round(T.stamens * open);
    for (let i = 0; i < n; i++) {
      const k = 0.04 + (open - 0.07) * (i + 0.5) / n, f = handRing(ax, i * 2.39996 + rnd() * 0.6, 1.05 + 0.5 * (rnd() - 0.5));
      const face = i % 2 ? _hdCross(ax, f.r) : f.n, ripe = rnd() < 0.85 ? C.anther : C.spent;
      const e = handSheet(B.pig, _hdAdd(at, _hdAdd(_hdMul(ax, len * k), _hdMul(f.r, girth(T.core, k, 0.9, 0.55) * 0.9))), f.t, face,
                          { len: T.stamen * (0.7 + 0.5 * rnd()), wid: 0.00045, rows: 1, cols: 1, profile: () => 1,
                            col: () => handLit(C.filament, 0.8) });
      handSheet(B.pig, e.at, f.t, face, { len: 0.0018, wid: 0.0014, rows: 1, cols: 1, profile: (x) => 1 - 0.3 * x,
                                         col: () => handLit(ripe, 0.5) });
    }
  }

  // A female's catkin in flower: a grey-green cylinder of fur set all over
  // with small flasks, a pale stigma on each and the dark tip of a scale under
  // every third. The lighter build is the cylinder alone.
  function pistillate(B, at, ax, len, seed) {
    const C = colours(), rnd = mulberry32(seed), rc = T.core * 1.1;
    if (!B.whole()) {
      handLathe(B.pig, at, ax, blunt(len, rc + T.pistil * 0.6), 6,
                (k, a) => handLit(handMix(C.ovary, C.stigma, 0.35 + 0.3 * Math.sin(a * 3 + k * 9)), 0.5));
      tuft(B, at, ax, len, rc + T.pistil * 0.6, T.pistil, C.ovary, C.stigma, seed);
      return;
    }
    handLathe(B.pig, at, ax, handEgg(len, rc, 6, 0.95, 0.45), 8, () => handLit(handMix(C.furFoot, C.ovary, 0.6), 0.45));
    for (let i = 0; i < T.pistils; i++) {
      const k = 0.04 + 0.93 * (i + 0.5) / T.pistils, az = i * 2.39996 + rnd() * 0.5;
      const f = handRing(ax, az, 0.95 + 0.4 * (rnd() - 0.5));
      const p = _hdAdd(at, _hdAdd(_hdMul(ax, len * k), _hdMul(f.r, girth(rc, k, 0.95, 0.45) * 0.9)));
      handSheet(B.pig, p, f.t, i % 2 ? _hdCross(ax, f.r) : f.n,
                { len: T.pistil * (0.8 + 0.4 * rnd()), wid: 0.0014, rows: 1, cols: 1, profile: (x) => 1 - 0.7 * x,
                  col: (x) => handLit(handMix(C.ovary, C.stigma, x), 0.5) });
      if (i % 3 === 0) {
        handSheet(B.pig, p, handRing(ax, az, 0.45).t, f.n, { len: 0.0014, wid: 0.001, rows: 1, cols: 1, profile: (x) => 1 - 0.6 * x,
                                                             col: (x) => handLit(handMix(C.ovary, C.tip, 0.3 + 0.7 * x), 0.2) });
      }
    }
  }

  // A female's catkin in seed, from `at` along `dir`: its short stalk and the
  // small leaves on it, a woolly axis arching toward the ground (-z) with its
  // weight, and the seed cases standing out all round it: narrow green flasks,
  // pale at the foot and drawn out to a beak. The lighter build is the mass of
  // them as one green spindle, with four in ten of them as flat points.
  function seedHead(B, at, dir, len, seed) {
    const C = colours(), rnd = mulberry32(seed), whole = B.whole(), sk = T.stalk / (len + T.stalk);
    const ax = handPath(at, dir, _hdUnit(_hdAdd(dir, [0, 0.1, -0.55])), len + T.stalk, B.n(6, 2), 1.2);
    const fat = whole ? T.core * 0.65 : T.flask[0] * 0.42;
    handTube(B.pig, ax, (k) => (k < sk ? 0.0009 : 0.0005 + girth(fat, (k - sk) / (1 - sk), 0.85, 0.5)), B.n(6, 4),
             (k) => handLit(k < sk ? C.rachis : handMix(C.wool, C.green, whole ? 0.45 + 0.25 * Math.sin(k * 50) : 0.8), 0.4));
    if (whole) {
      for (let i = 0; i < 3; i++) {
        const f = handRing(dir, 0.8 + i * 2.2 + rnd(), 0.9 + 0.3 * rnd());
        handSheet(B.pig, _hdAdd(at, _hdMul(dir, T.stalk * (0.3 + 0.2 * i))), f.t, f.n,
                  { len: 0.008 + 0.004 * rnd(), wid: 0.004, rows: 3, cols: 1, profile: handOutline(0.4, 0.2, 1.1, 0.85), bend: [0, -0.4],
                    col: (x) => handLit(handMix(C.bract, C.greenFoot, 0.3 * x), 0.5) });
      }
    }
    const n = whole ? T.flasks : Math.round(T.flasks * 0.4);
    for (let i = 0; i < n; i++) {
      const q = handAlong(ax, sk + (1 - sk) * (0.03 + 0.94 * (i + 0.5) / n));
      const f = handRing(q.dir, i * 2.39996 + rnd() * 0.5, 1.1 + 0.3 * (rnd() - 0.5));
      // The last toward the tip are the youngest, and smaller.
      const long = T.flask[0] * (0.8 + 0.35 * rnd()) * (1 - 0.35 * Math.pow((i + 0.5) / n, 3)), p = _hdAdd(q.at, _hdMul(f.r, 0.001));
      if (whole) {
        handLathe(B.pig, p, f.t, [[0, T.flask[1] * 0.55], [long * 0.26, T.flask[1]], [long, T.flask[1] * 0.12]], 3,
                  (k) => handLit(k < 0.3 ? C.greenFoot : k < 0.8 ? C.green : C.beak, 0.35));
      } else {
        handSheet(B.pig, p, f.t, _hdCross(q.dir, f.r), { len: long, wid: T.flask[1] * 2.2, rows: 1, cols: 1, profile: (x) => 1 - 0.88 * x,
                                                        col: (x) => handLit(handMix(C.green, C.beak, x), 0.35) });
      }
    }
  }

  // ── what the kin need besides ──

  // A place on a kin's own twig, `k` of the way along its line and `az` round
  // it: `at` on its bark, `rad` out, the way out from it there (`r`), and a
  // direction `lean` radians off it (`t`).
  function perch(line, k, az, lean, lift, rad) {
    const q = handAlong(line, k), out = [Math.sin(az), 0, Math.cos(az) + (lift || 0)];
    const r = _hdUnit(_hdSub(out, _hdMul(q.dir, _hdDot(out, q.dir))));
    return { at: _hdAdd(q.at, _hdMul(r, rad)), r: r, t: _hdUnit(_hdAdd(_hdMul(r, Math.sin(lean)), _hdMul(q.dir, Math.cos(lean)))) };
  }

  // One that has opened: its two halves curled back, dry and tan.
  function husk(B, p, t, len, wid, rows, C, rnd) {
    const n = _hdUnit(_hdAdd(_hdMul(_hdPerp(t), Math.cos(rnd() * 6.283)), _hdMul(_hdCross(t, _hdPerp(t)), Math.sin(rnd() * 6.283))));
    const turn = 2.2 + 1.6 * rnd();
    for (const s of [1, -1]) {
      handSheet(B.pig, p, t, _hdMul(n, s), { len: len, wid: wid, rows: rows, cols: 1, profile: (x) => (0.55 + 0.6 * Math.sin(3.0 * x)) * (1 - 0.6 * x),
        bend: (x) => 0.15 + turn * x * x, col: (x) => handLit(handMix(C.tan, C.tanDeep, 0.15 + 0.75 * x), 0.4) });
    }
  }

  // The foot of a catkin that comes with the leaves: a short stalk of its own,
  // small leaves folded along it, and the bud scale it came out of, kept at one
  // side. Returns where the catkin starts, and the way it heads.
  const toned = (k) => (T.foot.tone ? T.foot.tone.map((c) => c * k) : k);
  function foot(B, p, nd, S) {
    const C = colours(), F = T.foot, rnd = mulberry32(nd.seed + 5), whole = B.whole();
    const long = F.stalk[0] + (F.stalk[1] - F.stalk[0]) * nd.c, n = S.bare ? 0 : whole ? F.leaves[0] + Math.floor(rnd() * (F.leaves[1] - F.leaves[0] + 0.99)) : 2;
    const end = _hdAdd(p.at, _hdMul(p.t, long));
    if (whole) handTube(B.pig, [p.at, end], 0.0007, 4, handLit(C.stalk, 0.3));
    else handSheet(B.pig, p.at, p.t, p.r, { len: long, wid: 0.0014, rows: 1, cols: 1, profile: () => 1, col: () => handLit(C.stalk, 0.3) });
    const spin = rnd() * 6.283;
    for (let i = 0; i < n; i++) {
      const f = handRing(p.t, spin + i * 2.39996, F.off + 0.35 * (rnd() - 0.5)), k = 0.25 + 0.7 * (i + 0.5) / n;
      handLeaf(B, _hdAdd(p.at, _hdMul(p.t, long * k)), f.t, f.n, {
        len: F.leaf[0] + (F.leaf[1] - F.leaf[0]) * rnd(), wid: F.leaf[2] * (0.85 + 0.3 * rnd()), peak: 0.45, foot: 0.2, tip: 1.0,
        rows: 4, cols: 2, fold: F.fold, droop: 0.5 * rnd(), shade: toned(1.08 + 0.12 * rnd()) });
    }
    if (whole && F.scale) {
      const f = handRing(p.t, spin + 1.2, 0.75);
      handSheet(B.pig, p.at, f.t, f.n, { len: F.scale[0], wid: F.scale[1], rows: 3, cols: 2, profile: handOutline(0.4, 0.6, 0.9, 0.8), cup: 0.9,
        bend: [0.3, -0.1], col: (x) => handLit(handMix(C.husk, C.twigA, 0.4 * x), 0.06) });
    }
    return { at: end, dir: p.t };
  }

  // A tube with a knob at every other corner of it: anthers packed close, or
  // the crowd of threads' feet round a core. `col(k, up)`: up is 1 on a knob.
  // `twist`: how far each ring is turned from the last (0: studs, as on a cob).
  function knobbly(B, line, rad, sides, rings, deep, col, twist) {
    const at = B.pig.pos.length / 3;
    let n = null;
    for (let i = 0; i <= rings; i++) {
      const k = i / rings, q = handAlong(line, k);
      n = n ? _hdUnit(_hdSub(n, _hdMul(q.dir, _hdDot(n, q.dir)))) : _hdPerp(q.dir);
      const b = _hdCross(q.dir, n);
      for (let j = 0; j < sides; j++) {
        const up = (i + j) % 2, a = (j + (twist == null ? 0.25 : twist) * (i % 4)) / sides * 6.2832, r = rad(k) * (up ? 1 : 1 - deep);
        _hdVert(B.pig, _hdAdd(q.at, _hdAdd(_hdMul(n, Math.cos(a) * r), _hdMul(b, Math.sin(a) * r))), col(k, up), 9, 0);
      }
    }
    for (let i = 0; i < rings; i++) for (let j = 0; j < sides; j++) {
      const a = at + i * sides + j, d = at + i * sides + (j + 1) % sides;
      // A stud stands alone where each four corners are folded along the two low ones.
      if (twist === 0 && (i + j) % 2) B.pig.idx.push(a, d, d + sides, a, d + sides, a + sides);
      else B.pig.idx.push(a, d, a + sides, d, d + sides, a + sides);
    }
  }
  // A catkin's own outline along its line: full from near its foot, rounded off at its tip.
  const rounded = (rad, foot, end) => (k) => rad * Math.min(1, foot + 3 * k) * Math.pow(Math.max(0.01, 1 - Math.pow(k, end)), 0.6);

  // A male's catkin of long loose threads: a pale green core that shows
  // between them, each thread bare to the small anther at its end, sweeping
  // toward the catkin's tip. The ones drawn singly are a third of a real one's:
  // the kit's hair, stood along the core in ribbons, is the crowd behind them.
  function brush(B, line, S, nd) {
    const C = colours(), rnd = mulberry32(nd.seed), whole = B.whole(), n = whole ? S.threads : S.light;
    if (whole) knobbly(B, line, rounded(S.core, 0.5, 5), 6, 8, 0.22, (k, up) => handLit(handMix(C.dots, C.body, up ? 1 : 0.62), 0.4));
    else handTube(B.pig, line, rounded(S.core, 0.5, 5), 3, handLit(C.body, 0.4), 0.2);
    const spin = rnd() * 6.283, ribs = whole ? 6 : S.light < 20 ? 2 : 3;
    for (let j = 0; j < ribs; j++) {
      const a = spin + j * 6.2832 / ribs;
      handFringe(B.fuzz, line, (k) => handRing(handAlong(line, k).dir, a, S.sweep[0] + (S.sweep[1] - S.sweep[0]) * k).t, S.core + S.thread * 0.95,
                 () => handLit(C.filament, 0.85), handRun(HAND_COAT, whole ? 0.4 : 0.6, rnd()), 0);
    }
    for (let i = 0; i < n; i++) {
      const x = (i + 0.5) / n, q = handAlong(line, 0.02 + 0.97 * x);
      const f = handRing(q.dir, i * 2.39996 + rnd() * 0.6, S.sweep[0] + (S.sweep[1] - S.sweep[0]) * x + 0.4 * (rnd() - 0.5));
      const side = _hdUnit(_hdCross(f.t, _hdAdd(q.dir, _hdMul(_hdCross(q.dir, f.r), 2 * rnd() - 1)))), at = _hdAdd(q.at, _hdMul(f.r, S.core * 0.7));
      const long = S.thread * (0.66 + 0.5 * rnd());
      sliver(B, at, f.t, side, long, whole ? 0.00055 : 0.0013, 1, handLit(C.filament, 0.85), handLit(whole ? C.filament : handMix(C.filament, C.anther, 0.35), 0.8));
      if (whole) {
        const c = handLit(rnd() < 0.2 ? C.spent : C.anther, 0.5);
        kite(B, _hdAdd(at, _hdMul(f.t, long)), _hdUnit(_hdAdd(f.t, _hdMul(side, rnd() - 0.5))), side, 0.0013, 0.0011, 0.5, c, c);
      }
    }
  }

  // One not open yet: its anthers packed close, still grey and silky at its tip where it has any silk.
  function shut(B, line, S) {
    const C = colours();
    const col = (k, up) => handLit(k > 0.86 && !S.plain ? C.silver : handMix(handMix(C.young, C.furFoot, S.plain ? 0 : Math.max(0, k * 1.6 - 0.8)), C.knob, up ? 0.9 : 0), 0.3);
    if (B.whole()) knobbly(B, line, rounded(S.young[1], 0.6, 4), 10, 12, 0.2, col, 0);
    else handTube(B.pig, line, rounded(S.young[1], 0.6, 4), 4, (k) => col(k, 0.5), 0.3);
  }

  // The silk an opened one lets go: a white mass of it about the catkin, uneven,
  // grey where you see into it, its hairs lying every way over it and standing
  // off its edge, and the curled cases on it.
  function fluff(B, line, S, C, rnd) {
    const a = rnd() * 6.283, w = S.fluff * (0.85 + 0.3 * rnd());
    const lump = (k) => w * Math.pow(Math.sin(Math.PI * (0.07 + 0.84 * k)), 0.6) * (0.82 + 0.18 * Math.sin(8 * k + a));
    if (!B.whole()) { frill(B, line, (k) => lump(k) * 1.7, 5, (k, out) => handLit(_hdMul(C.cotton, out ? 1 : 0.85), 0.7)); return; }
    knobbly(B, line, lump, 7, 6, 0.3, (k, up) => handLit(_hdMul(C.cotton, up ? 0.92 : 0.7), 0.7));
    for (let j = 0; j < 7; j++) {
      handFringe(B.fuzz, line, (k) => handRing(handAlong(line, k).dir, a + j * 0.8976, 1.4 - 0.7 * k).t, w + S.tuft * (0.7 + 0.6 * rnd()), () => handLit(C.cotton, 0.85),
                 handRun(HAND_SILK, 0.7, rnd()), 0);
    }
    for (let j = 0; j < 12; j++) {
      const q = handAlong(line, 0.05 + 0.75 * (j + rnd()) / 12), f = handRing(q.dir, a + j * 2.39996, 0.35 + 0.8 * rnd());
      handSheet(B.fuzz, _hdAdd(q.at, _hdMul(f.r, w * 0.85)), f.t, _hdUnit(_hdAdd(f.r, _hdMul(_hdCross(q.dir, f.r), rnd() - 0.5))), { len: S.tuft * (1.2 + 0.6 * rnd()), wid: S.tuft * 1.5, rows: 1, cols: 1,
        profile: () => 1, uv: HAND_TUFT, col: () => handLit(C.cotton, 0.85) });
    }
  }

  // A female's: her seed cases each on a stalk of its own, loose enough round
  // the axis that it shows between them. In seed the ripe ones have opened,
  // curled back and let their cotton go (`burst`: this catkin has).
  function strand(B, line, long0, S, nd, burst) {
    const C = S.full ? (colours(), T.D) : colours(), rnd = mulberry32(nd.seed), whole = B.whole();
    const lump = burst && S.fluff ? S.fluff * 0.6 : 0, n = Math.round((whole ? S.pods : S.light) * long0 / S.len[1] * (lump ? 0.8 : 1));
    // So close-set in flower that all that shows of them is their backs: a plump cone, cobbled.
    if (S.cobbled) {
      knobbly(B, line, rounded(S.axis, 0.72, 4), whole ? S.cobbled[0] : 5, whole ? S.cobbled[1] : 4, whole ? 0.17 : 0,
              (k, up) => handLit(whole ? (up ? handMix(C.green, C.beak, 0.2 + 0.6 * rnd()) : C.ovary) : handMix(C.green, C.ovary, 0.4), 0.4), 0);
      return;
    }
    if (lump) fluff(B, line, S, C, rnd);
    else handTube(B.pig, whole ? line : [line[0], line[line.length - 1]], (k) => S.axis * (1 - 0.55 * k), B.n(4, 3), handLit(burst ? C.tan : C.rachis, 0.3));
    for (let i = 0; i < n; i++) {
      const x = (i + 0.5) / n, q = handAlong(line, 0.05 + 0.93 * x), small = 1 - S.taper * x * x * x;
      const f = handRing(q.dir, i * 2.39996 + rnd() * 0.5, S.sweep[0] + (S.sweep[1] - S.sweep[0]) * x * x + 0.3 * (rnd() - 0.5));
      const long = S.pod[0] * (0.85 + 0.3 * rnd()) * small, stem = S.stem * (0.8 + 0.4 * rnd()) * small, from = _hdAdd(q.at, _hdMul(f.r, S.axis * 0.6 + (whole ? lump : 0)));
      const p = _hdAdd(from, _hdMul(f.t, stem)), side = i % 2 ? _hdCross(q.dir, f.r) : f.n, gone = burst ? rnd() < 0.85 : false;
      const g = handMix(C.green, C.ovary, rnd() * 0.6);
      if (!whole) {
        sliver(B, _hdAdd(p, _hdMul(f.t, long * 0.15)), f.t, side, long * (lump ? 1.4 : 0.85), S.pod[1] * (gone ? 3.2 : 2.5), 0,
               handLit(gone ? C.tan : g, 0.4), handLit(gone ? C.tanDeep : C.beak, 0.4));
        continue;
      }
      if (stem > 0.0005 && !lump) sliver(B, from, f.t, side, stem + long * 0.1, 0.0006, 0, handLit(gone ? C.tan : C.rachis, 0.4), handLit(gone ? C.tan : C.rachis, 0.4));
      if (gone) husk(B, p, f.t, long * (lump ? 1.4 : 1.1), S.pod[1] * (lump ? 1.4 : 1.5), lump ? 3 : 4, C, rnd);
      else pod(B, p, f.t, long, S.pod[1] * (0.85 + 0.3 * rnd()), S.belly, handLit(C.rachis, 0.4), handLit(g, 0.4), handLit(C.beak, 0.45));
    }
    if (!burst || !S.cotton) return;
    for (let i = 0; i < (whole ? S.cotton : 0); i++) {
      const q = handAlong(line, 0.1 + 0.85 * rnd()), f = handRing(q.dir, rnd() * 6.283, 0.9 + 0.7 * rnd());
      handSheet(B.fuzz, _hdAdd(q.at, _hdMul(f.r, 0.001)), f.t, _hdCross(q.dir, f.r), { len: S.tuft * (1 + 0.55 * rnd()), wid: S.tuft, rows: 1, cols: 1, profile: () => 1,
        uv: HAND_TUFT, col: () => handLit(C.cotton, 0.8) });
    }
  }

  // A kin's twig with its catkins open among the leaves, or in seed: a thin
  // dark twig of its own that ties them together, and at each bud a leafy stalk
  // with a catkin at its end.
  function spray(B, o) {
    const C = colours(), v = o.v % 3, S = T.sprays[o.stage][o.kind], nodes = layout(o), L = o.H * (T.end || 0.97), rnd = mulberry32(31 + v * 977);
    const bow = T.rod[2] * (rnd() < 0.5 ? 1 : -1), sag = T.rod[2] * (0.4 + 0.6 * rnd());
    const line = handPath([0, 0, 0], [bow, 1, sag], [-bow, 1, -sag], L, B.n(6, 2), 1);
    handTube(B.pig, line, (k) => (T.rod[0] + (T.rod[1] - T.rod[0]) * k) * (B.whole() ? 1 : 0.8), B.n(5, 3), handLit(C.stem, 0.08), 1.5);
    // It ends in the young leaves of this year's shoot, and leaves stand about its foot.
    const F = T.foot;
    for (let i = 0, n = F.ends || [8, 1.3]; i < (S.bare ? 0 : B.n(n[0], 4)); i++) {
      const low = i % 2, q = handAlong(line, low ? 0.02 : 1), f = handRing(q.dir, i * 2.39996 + v, low ? 1.0 : 0.3 + 0.08 * i);
      handLeaf(B, _hdAdd(q.at, _hdMul(q.dir, low ? 0 : -0.002 * i)), f.t, f.n, { len: F.leaf[1] * (1.05 + 0.5 * rnd()), wid: F.leaf[2] * n[1], peak: 0.45, foot: 0.2, tip: 1.0,
        rows: 4, cols: 2, fold: F.fold * 0.7, droop: 0.5 * rnd(), shade: toned(1.1) });
    }
    for (const nd of nodes) {
      const p = perch(line, nd.k, nd.az, S.off + 0.45 * (nd.c - 0.5), S.lift, T.rod[0] * 0.8), f = foot(B, p, nd, S);
      const young = S.shut && nd.rank < S.shut[v], burst = !!S.burst && nd.rank < S.burst[v];
      const len = young ? S.young[0] * (0.8 + 0.4 * nd.b) : S.len[0] + (S.len[1] - S.len[0]) * nd.b;
      // It curves a little as it goes: up toward the light, or over with its weight.
      const at = handPath(f.at, f.dir, _hdUnit(_hdAdd(f.dir, [0, 0.12 - S.bend, S.bend])), len, B.n(5, 2), 1);
      if (young) shut(B, at, S); else if (S.threads) brush(B, at, S, nd); else strand(B, at, len, S, nd, burst);
    }
  }

  // ── a poplar's, which hang ──

  // A seed case that is an egg, not a flask: a point at each end, `sides` round.
  function egg(B, p, t, len, rad, sides, c0, c1, c2) {
    const n = _hdPerp(t), b = _hdCross(t, n), at = B.pig.pos.length / 3;
    _hdVert(B.pig, p, c0, 9, 0);
    for (const [k, r, c] of [[0.28, 0.94, c0], [0.62, 0.86, c1]]) for (let j = 0; j < sides; j++) {
      const a = j / sides * 6.2832;
      _hdVert(B.pig, _hdAdd(p, _hdAdd(_hdMul(t, len * k), _hdAdd(_hdMul(n, Math.cos(a) * rad * r), _hdMul(b, Math.sin(a) * rad * r)))), c, 9, 0);
    }
    _hdVert(B.pig, _hdAdd(p, _hdMul(t, len)), c2, 9, 0);
    for (let j = 0; j < sides; j++) {
      const a = at + 1 + j, d = at + 1 + (j + 1) % sides, e = a + sides, f = d + sides;
      B.pig.idx.push(at, d, a, a, d, e, d, f, e, e, f, at + 1 + 2 * sides);
    }
  }

  // One hanging catkin along `line`. A male's is tiers of flowers, each a comb of
  // anthers, gold toward its foot and wine-red toward its tip, on a pale axis that
  // shows where one has gone. A female's is a string of green beads: small in
  // flower with a pale stigma on each, and by June egg-shaped seed cases in five
  // ranks. `few`: how many hang in this part, for the lighter build.
  function tassel(B, line, len, S, few, rnd) {
    const C = colours(), whole = B.whole();
    if (S.tier) {
      const from = 0.34 * rnd(), ease = (k) => k * k * (3 - 2 * k);
      const wine = (k) => S.wine[0] + (S.wine[1] - S.wine[0]) * ease(Math.min(1, Math.max(0, k - from) * 1.55));
      const gold = S.wine[1] < 0.5 ? C.spentGold : C.gold;
      const round = (k) => Math.min(1, 0.75 + 3 * k) * (k > 0.93 ? 0.7 : 1);
      if (!whole) {
        frill(B, line, (k) => S.rad * 1.05 * round(k), 12, (k, out) =>
          handLit(_hdMul(wine(k) + 0.5 * (rnd() - 0.5) > 0.5 ? handMix(C.wine, C.flush, 0.16) : handMix(gold, C.wine, 0.1), out ? 0.95 : 0.62), 0.25));
        return;
      }
      // Six flowers to a tier, each a comb of anthers of one colour: four slips side
      // by side, one edge of each dark and the other bright, rooted on the axis and
      // standing out at the far end, every flower turned a little its own way.
      handTube(B.pig, line, S.rad * 0.38, 4, (k) => handLit(_hdMul(handMix(C.axis, C.wine, Math.sqrt(wine(k))), 1 - 0.5 * wine(k)), 0.3), 1);
      const n = Math.round(len / S.tier), sides = 12;
      for (let i = 0; i < n; i++) for (let j = i % 2; j < sides; j += 2) {
        if (rnd() < S.gaps) continue;
        const k = (i + 0.5) / n, q = handAlong(line, k), red = rnd() < wine(k), r = S.rad * round(k), at = B.pig.pos.length / 3;
        const hued = red ? _hdMul(C.wine, 1.1 - 0.4 * k * k * S.wine[1]) : handMix(gold, C.wine, 0.14 * rnd()), bright = red ? handMix(hued, C.flush, 0.55) : hued;
        const dj = 0.4 * (rnd() - 0.5), di = 0.4 * (rnd() - 0.5), out = 0.88 + 0.28 * rnd(), up = rnd() < 0.4 ? -1 : 1, spin = 1.0 * (rnd() - 0.5);
        const cs = Math.cos(spin), sn = Math.sin(spin);
        const on = (y, x, rr, c) => {
          const f = handRing(q.dir, (j + dj + y * cs - x * sn) / sides * 6.2832, 1.5708).t;
          _hdVert(B.pig, _hdAdd(q.at, _hdAdd(_hdMul(q.dir, (di + up * (x * cs + y * sn * 0.6)) * S.tier), _hdMul(f, rr * r))), c, 9, 0);
        };
        for (let e = 0; e < 4; e++) {
          const y = (e - 2) * 0.52, tone = 0.72 + 0.44 * rnd(), v = at + 4 * e, foot = 0.5 + 0.34 * (rnd() - 0.5), rr = out * (e === 1 || e === 2 ? 1 : 0.92) * (0.92 + 0.18 * rnd());
          on(y, -0.5, 0.64, handLit(_hdMul(hued, 0.26 * tone), 0.2));
          on(y + 0.53, -0.54, 0.7, handLit(_hdMul(hued, 0.68 * tone), 0.3));
          on(y, foot - 0.05, rr * 0.92, handLit(_hdMul(hued, 0.4 * tone), 0.25));
          on(y + 0.52, foot, rr, handLit(_hdMul(bright, 1.12 * tone), 0.45));
          B.pig.idx.push(v, v + 2, v + 1, v + 1, v + 2, v + 3);
        }
        if (rnd() < 0.22) sliver(B, q.at, handRing(q.dir, (j + rnd()) / sides * 6.2832, 1.2).t, q.dir, r * 1.75, 0.0009, 0, handLit(C.soot, 0.1), handLit(C.soot, 0.1));
      }
      return;
    }
    const big = S.bead[0] > 0.005, n = whole ? S.beads : big ? Math.round(66 / few) : 0;
    if (whole) handTube(B.pig, line, (k) => 0.0011 * (1 - 0.5 * k), 4, handLit(C.axis, 0.35));
    else frill(B, line, (k) => S.bead[0] * (big ? 0.55 : 0.95) * (1 - 0.35 * k * k * k), big ? 8 : 10,
               (k, out) => handLit(handMix(big ? C.green : C.bead, out ? C.ovary : C.stigma, out ? 0.4 : 0.15), 0.4));
    for (let i = 0; i < n; i++) {
      const x = (i + 0.5) / n, q = handAlong(line, 0.03 + 0.96 * x), small = (1 - 0.4 * Math.pow(x, 5)) * (0.9 + 0.2 * rnd());
      const f = handRing(q.dir, i * 2.5133 + 0.35 * (rnd() - 0.5) + x * 1.2, S.sweep + 0.2 * (rnd() - 0.5));
      const own = (S.stalk || 0) * (0.7 + 0.6 * rnd()) * small, L = S.bead[0] * small, R = S.bead[1] * small, from = _hdAdd(_hdAdd(q.at, _hdMul(f.r, 0.0007)), _hdMul(f.t, own));
      const g = handLit(handMix(big ? C.green : C.bead, C.ovary, rnd()), 0.4), tip = handLit(big ? handMix(C.green, C.beak, 0.45) : C.stigma, 0.4);
      if (own && whole) sliver(B, q.at, f.t, f.n, own * 1.15, 0.0009, 1, handLit(C.axis, 0.35), handLit(C.axis, 0.35));
      if (S.cotton && rnd() < S.cotton) { split(B, from, f, L, R, rnd); continue; }
      if (whole && big) egg(B, from, f.t, L, R, 5, g, g, tip); else pod(B, from, f.t, L, R, 0.42, g, g, tip);
      if (whole && !big) sliver(B, _hdAdd(from, _hdMul(f.t, L * 0.92)), handRing(q.dir, i * 2.5133 + 1, 1).t, q.dir, 0.0014, 0.0012, 1, tip, tip);
    }
  }

  // A cottonwood's case, split: its valves curled back, and the silk of its seeds hung out of
  // it in a soft white mass (39325100), the hairs standing off its edge (+y is down).
  function split(B, p, f, len, rad, rnd) {
    const C = T.C, way = _hdUnit([0.8 * f.r[0] + 0.5 * (rnd() - 0.5), 0.85, 0.8 * f.r[2] + 0.5 * (rnd() - 0.5)]), long = len * (1.3 + 0.9 * rnd()), w = len * (0.42 + 0.22 * rnd()), a = 6.283 * rnd();
    if (!B.whole()) { sliver(B, p, way, _hdCross(way, f.n), long, 1.3 * len, 1, handLit(_hdMul(C.cotton, 0.9), 0.7), handLit(C.cotton, 0.8)); return; }
    husk(B, p, f.t, len * 1.05, rad * 0.95, 3, C, rnd);
    const line = handPath(_hdAdd(p, _hdMul(f.t, 0.3 * len)), f.t, way, long, 4, 0.8);
    knobbly(B, line, (k) => w * Math.pow(Math.sin(Math.PI * (0.06 + 0.86 * k)), 0.7) * (0.82 + 0.18 * Math.sin(7 * k + a)), 7, 5, 0.2, (k, up) => handLit(_hdMul(C.cotton, up ? 0.94 : 0.82), 0.8));
    for (let j = 0; j < 8; j++) {
      const q = handAlong(line, 0.05 + 0.92 * (j + rnd()) / 8), g = handRing(q.dir, a + j * 2.39996, 0.5 + 0.8 * rnd());
      handSheet(B.fuzz, _hdAdd(q.at, _hdMul(g.r, 0.8 * w)), g.t, _hdUnit(_hdAdd(g.r, _hdMul(_hdCross(q.dir, g.r), rnd() - 0.5))), { len: len * (0.55 + 0.4 * rnd()), wid: 0.95 * len, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => handLit(C.cotton, 0.85) });
    }
  }

  // A bud that has opened: three or four boat-shaped scales, dark and shining,
  // standing off round where the catkins came out, and now and then the leaf bud
  // among them, still shut and gold-green at its tip.
  function opened(B, at, ax, leafBud, rnd) {
    const C = colours(), spin = rnd() * 6.283, n = B.whole() ? 4 : 2, bud = T.tipBud;
    for (let i = 0; i < n; i++) {
      const f = handRing(ax, spin + i * 6.2832 / n + 0.3 * rnd(), 0.75 + 0.35 * rnd());
      handSheet(B.pig, at, f.t, f.n, { len: bud[0] * (0.75 + 0.3 * rnd()), wid: bud[2] || 0.0085, rows: B.n(4, 2), cols: B.n(2, 1), profile: handOutline(0.45, 0.45, 1.1, 0.8), cup: 1.1,
        bend: [0.25, -0.35], col: (x) => handLit(handMix(C.scale, C.rim, 0.15 + 0.6 * x), 0.12) });
    }
    if (leafBud) {
      handLathe(B.pig, at, ax, handEgg(bud[0] * 1.25, bud[1], B.n(5, 2), 0.7, 0.9), B.n(6, 3),
                (k) => handLit(k > 0.55 ? handMix(C.rim, C.budTip, (k - 0.55) * 2.2) : handMix(C.scale, C.rim, k * 1.6), 0.15));
    }
  }

  // The poplar's part. Before its leaves: a length of bare twig with catkins
  // hanging from its opened buds, plumb whatever way the twig runs, so there is a
  // build for each of five slopes of it (`rise`, the part's `slopes`). Three until
  // V4.71, none for a twig that dips, and a quarter of them do: there they stood out
  // from plumb by as much as sixty degrees. In leaf: the catkins of one shoot alone,
  // from its end, straight down (+y is down then). Each has numbers of its own
  // (`of`), so that the lighter build's hangs where the full one's does.
  function hung(B, o) {
    const S = T.hung[o.stage][o.kind], rnd = o.rnd, band = o.v % T.rise.length, of = (seed, j) => mulberry32(seed + 7919 * j);
    // (On a twig that dips, short of the part's end by as far as a catkin off its tip hangs on past it.)
    const L = Math.min(o.H * 0.97, o.H * 1.05 - Math.max(0, -Math.sin(T.rise[band])) * S.len[1]);
    const line = (at, d0, down, len, turn) => handPath(at, d0, down, len, B.n(6, 3), turn || 0.55);
    if (!UPON[o.stage]) {
      const n = S.each[o.v % S.each.length], spin = rnd() * 6.283, seed = Math.floor(rnd() * 1e6);
      for (let j = 0; j < n; j++) {
        const own = of(seed, j), a = spin + j * 6.2832 / n, len = S.len[0] + (S.len[1] - S.len[0]) * own(), out = [Math.cos(a), 1.3, Math.sin(a)];
        tassel(B, line([Math.cos(a) * 0.004, 0.002, Math.sin(a) * 0.004], _hdUnit(out), _hdUnit([Math.cos(a) * 0.1, 1, Math.sin(a) * 0.1]), len), len, S, n, own);
      }
      return;
    }
    const nodes = layout(o), el = T.rise[band], down = [0, -Math.sin(el), -Math.cos(el)];
    wood(B, o, L);
    const each = nodes.map((nd, i) => S.each[(i + o.v) % S.each.length]), all = each.reduce((a, b) => a + b, 0);
    nodes.forEach((nd, i) => {
      const s = seat(nd.k, nd.az, L, 0.75, 0.3), n = each[i], last = i === nodes.length - 1;
      opened(B, s.at, s.t, last || nd.c > 0.6, of(nd.seed, 0));
      for (let j = 0; j < n; j++) {
        const own = of(nd.seed, j + 1), f = handRing(s.t, nd.a * 6 + j * 6.2832 / n, 0.7), len = S.len[0] + (S.len[1] - S.len[0]) * own();
        const lean = _hdUnit(_hdAdd(down, [0.16 * (own() - 0.5), 0.16 * (own() - 0.5), 0.16 * (own() - 0.5)]));
        const near = len > 0.08 ? 0.55 * Math.pow(0.08 / len, 4) : 0;        // (a long one turns down as near its bud as a short one)
        tassel(B, line(_hdAdd(s.at, _hdMul(f.t, 0.003)), _hdUnit(_hdAdd(f.t, _hdMul(down, 0.5))), lean, len, near), len, S, all, own);
      }
    });
  }

  // A part's picture is framed by how far the part reaches from its own axis
  // (15ia-handcards.js _hdCardBounds), and a twig in bud reaches a centimetre
  // on a length of twenty-five. Framed so, its picture's smaller copies smear
  // every bud along the twig: from a metre the twig was a straw-coloured blade
  // with no bud on it, and from four the crown was beige. One point of no size
  // out at `far` has the picture taken as wide as it is long, and a bud stays
  // a dot across the yard. (A twig of sleeping buds wants the narrow frame: a
  // line a texel wide is lost in a wide one.)
  function framed(B, far) {
    const at = B.pig.pos.length / 3;
    for (let i = 0; i < 3; i++) _hdVert(B.pig, [far, 0, 0], [0, 0, 0, 0], 9, 0);
    B.pig.idx.push(at, at + 1, at + 2);
  }

  // The twig in one stage: `rest`, its buds asleep in their scales; `bud`,
  // every catkin silver; `flower`, the first of them open (a male's or a
  // female's, as the plant is) among silver ones; `green`, a female's seed
  // heads along the foot of the leafy shoot her twig has become. Anything else
  // is the twig and the empty scales. It is `o.H` long: the part's own length, or
  // the length of the shoot it stands in place of in a picture of a whole branch
  // end (`sit.twig`, 22k-woodyparts.js), with as many buds as that has room for.
  //
  // Asleep, only the twig's tip is drawn (`tips` of it, the part's foot that
  // far back from the twig's end): a picture's smaller copies keep a line a
  // texel wide however thin the twig, and the whole quarter metre on every twig
  // end made the winter crown a dark mop from ten metres.
  function build(B, o) {
    Y0 = 0;                      // (until V4.86 a flowering twig took the last winter twig's, and hung up to 14 cm along)
    if (T.sprays && (T.sprays[o.stage] || {})[o.kind]) return spray(B, o);
    if (T.hung && (T.hung[o.stage] || {})[o.kind]) return hung(B, o);
    const C = colours(), L = o.H * 0.97, st = o.stage, v = o.v % 3, nodes = layout(o), n = nodes.length;
    const male = o.kind === 'male', opened = T.open ? Math.round(T.open[v] * n) : 0;
    if (st === 'rest' || (st === 'bud' && T.late)) Y0 = L * (1 - T.tips);
    if (st === 'green' && !male && T.heads) {
      // In leaf the twig lies along a leafy shoot, which has its own stem: only the seed heads are drawn.
      const h = Math.min(n, T.heads[v]);
      for (let j = 0; j < h; j++) {
        const nd = nodes[j], s = seat(T.span * (0.08 + 0.9 * (j + 0.2 + 0.6 * nd.c) / h), nd.az, L, T.lean.green + 0.35 * (nd.a - 0.5), 0.5);
        seedHead(B, s.at, s.t, T.head[0] + (T.head[1] - T.head[0]) * nd.b, nd.seed);
      }
      return;
    }
    wood(B, o, L);
    if (T.frame[st]) framed(B, T.frame[st]);
    for (const nd of nodes) {
      if (st === 'rest') {
        if (nd.k * L < Y0 + 0.004) continue;
        const s = seat(nd.k, nd.az, L, T.lean.bud * 0.7, 0);
        asleep(B, s.at, s.t, T.rest[0] * (0.8 + 0.4 * nd.b), T.rest[1] * (0.9 + 0.2 * nd.c));
      } else if (st === 'bud' || (st === 'flower' && nd.rank >= opened)) {
        if (nd.k * L < Y0) continue;
        // Still in its fur; in the month the others open it has grown a little.
        const s = seat(nd.k, nd.az, L, T.lean.bud + 0.15 * (nd.c - 0.5) + (st === 'flower' ? 0.12 : 0), 0);
        const big = (st === 'flower' ? 1.12 : 1) * (0.84 + 0.32 * nd.b);
        pussy(B, s.at, s.t, T.bud[0] * big, T.bud[1] * (0.92 + 0.16 * nd.c) * Math.sqrt(big), nd.seed);
      } else if (st === 'flower') {
        const s = seat(nd.k, nd.az, L, T.lean.flower + 0.3 * (nd.c - 0.5), 0), span = male ? T.male : T.female;
        const len = span[0] + (span[1] - span[0]) * nd.b;
        // The first to open are open to their tips; the last only at the foot.
        if (male) staminate(B, s.at, s.t, len, Math.min(1, 0.55 + 0.6 * (1 - nd.rank / Math.max(1, opened))), nd.seed);
        else pistillate(B, s.at, s.t, len, nd.seed);
      } else {
        const s = seat(nd.k, nd.az, L, T.lean.bud, 0);
        handLathe(B.pig, s.at, s.t, [[-0.0003, 0.0006], [0.0012, 0.0013], [0.0026, 0.0011]], B.n(6, 4),
                  (k) => handLit(handMix(C.scale, C.rim, k), 0.05));
      }
    }
  }

  // Its year, from the plant's own months (22k-woodyparts.js woodyYear): in
  // bud in its first month of flower, open in its last (a single month is
  // open), what its kind carries in the month after, and its buds asleep on
  // the bare twigs from leaf fall until then.
  function stage(p, month, kind) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return '';       // nearly gone, it carries none
    const y = woodyYear(p, month);
    if (y.bloom === null) return '';
    if (y.bloom >= 0 && y.bloom <= 1) return y.bloom < 0.5 ? 'bud' : 'flower';
    if (y.bloom > 1 && y.bloom < 2.5) return AFTER[kind] || '';
    return y.bare ? 'rest' : '';
  }

  // A kin's: the same year, but in its recorded fruit months a female carries
  // her seed (a month recorded as both is one of flower); and a row may put its own word for one of these (`year`: the
  // poplar is in flower in the first of its months, and past it in the last). `held`: her cotton on the bare twigs.
  const kinStage = (K) => (p, month, kind) => {
    const s = stage(p, month, kind), y = woodyYear(p, month), here = !((p.opacity == null ? 1 : p.opacity) < 0.25);
    if (here && y.fruit !== null && y.fruit >= 0 && y.fruit <= 1 && !(y.bloom >= 0 && y.bloom <= 1)) return SEEDS[kind] || '';
    return here && y.held && y.bare && HELD[kind] && K.sprays && K.sprays.held ? 'held' : (K.year && K.year[s]) || s;
  };

  for (const key in KINDS) {
    const K = KINDS[key];
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, kinds: ['female', 'male'], spread: K.spread,
      parts: [{
        name: 'catkins', len: K.len, wid: K.wid, variants: K.variants || 3, far: 'cross', tile: 128, stage: K.kin ? kinStage(K) : stage,
        alike: ['rest', 'bud'],            // asleep and in bud a male's twig is a female's: built and pictured once
        sit: { share: (s) => (K.sit[s] || K.sit.bud)[0], most: (s) => (K.sit[s] || K.sit.bud)[1],
               how: (s) => (K.hung && K.hung[s] && !UPON[s] ? 'hang' : 'along'),
               back: (s) => (K.sit[s] || K.sit.bud)[2],
               ends: (s) => K.ends[s] || 0,
               twig: (s) => ((s === 'bud' && !K.late) || (s === 'flower' && !K.sprays) ? 'whole' : K.sprays && K.sprays[s] ? 'beside' : '') },
        build: (B, o) => { T = K; build(B, o); },
      }],
    };
    if (K.rise) WOODY_MODELS[key].parts[0].slopes = K.rise;
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, KINDS: KINDS };
})();

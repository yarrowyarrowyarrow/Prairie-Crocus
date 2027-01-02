// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── A species' own bark (V4.63, F369) ───────────────────────────────────────
//
// The owner, on the reference page, 21 December 2026, of the Paper Birch:
// *"The paper birch has a very unique papery appearance which changes as the
// plant ages and grows."* Of the Balsam Poplar: *"The bark of a mature one is
// cracked and 2 toned."*
//
// The catalogue has one colour and one of five words for a bark. A bark is
// more than that, and it is not one thing on one tree: it goes by how thick
// the wood is and, on an old trunk, by how near the ground. So a species here
// has `looks`, each a pattern (02f-bark.js) with four colours, worn from one
// thickness of wood to the next. **The change with age needs nothing more**:
// a young tree's trunk is thin wood, so it wears what a grown tree's limbs
// do, and whitens or cracks as the year slider thickens it.
//
// Read from the photographs the owner picked for each bark (iNaturalist photo
// ids in each row). Colours are read off them by eye and by the owner's
// clicks; the thicknesses at which one look gives way to the next are
// estimates (P9), from stems whose size can be judged beside a hand or a leaf
// in the same photographs. The catalogue's `bark_color` and `bark_texture`
// are not changed: every other species, and every one of these drawn by rule,
// wears its class at its true size round its own stems (BARK_LOOKS there).

const WOODY_BARKS = {
  // 571664145 (white, dashes in broken lines, curls at its edges), 348354478
  // (a tan-white bole, dashes a centimetre to four long), 41011289 (an old
  // foot, dark and broken, pink where a layer has gone), 8683551 (copper
  // under the paper, its pale pores in lines), 253558234 (the dark brow over
  // a limb), 651403988 and 74028416 (white limbs, dark red-brown twigs).
  'betula papyrifera': {
    lift: 1.34,
    twig: ['#4b3029', 0.0045, 0.0100],
    looks: [
      { sheet: 'pores', face: ['#5f3a2c', '#80523f'], under: '#a87a5a', mark: '#cdb39a' },
      { sheet: 'paper', from: [0.012, 0.030], face: ['#f4f3f0', '#e4ddd6'], under: '#dcb7a2', mark: '#292423' },
    ],
    foot: { sheet: 'old', from: [0.065, 0.125], up: 1.1, face: ['#7b7169', '#4d4640'], under: '#ddd2c4', mark: '#241f1c' },
    // The dark brow over a limb, and slips of paper rolled back off the bole.
    brow: '#2b2522', curls: { ribbons: 14, rolls: 6, from: 0.035, out: '#efeae3', back: '#dac3b4' },
  },
  // 349412119 and 361491683 (pale flat ridges, dark furrows between them),
  // 446686561 (the same up a tall trunk), 715376301 (a young stem: smooth,
  // grey-tan, faintly lined across).
  'populus balsamifera': {
    lift: 1.35,
    twig: ['#6a5946', 0.0045, 0.0120],
    looks: [
      { sheet: 'smooth', face: ['#a79c89', '#8a8170'], under: '#b9b09c', mark: '#4f473c' },
      { sheet: 'furrow', from: [0.055, 0.120], face: ['#c7c4be', '#9f988f'], under: '#8b7c6b', mark: '#2e2823' },
    ],
  },
  // 611148120 and 2256716 (crimson, small pale pores, a pale ring at each
  // joint), 617348929 (wine-red wands in winter), 148408129 (an old stem
  // near its foot, grey-green to brown).
  'cornus sericea': {
    lift: 1.2,
    looks: [
      { sheet: 'stem', face: ['#a82a40', '#7c2033'], under: '#c04a5c', mark: '#d3b0a6' },
      { sheet: 'smooth', from: [0.016, 0.028], face: ['#7f5a50', '#6a4a3f'], under: '#8f6f60', mark: '#3e2d27' },
    ],
  },
  // 619955397 and 345424582 (dark grey stems, paler thin wood, the last of each
  // twig rust), 117211969 and 348172505 (grey twigs, a brown scurf at the tip).
  'elaeagnus commutata': {
    lift: 1.25,
    twig: ['#8b6c52', 0.0022, 0.0048],
    looks: [
      { sheet: 'smooth', face: ['#8d877f', '#716b64'], under: '#9b938a', mark: '#463f38' },
      { sheet: 'smooth', from: [0.010, 0.022], face: ['#6d6761', '#534e49'], under: '#7d766f', mark: '#322d29' },
    ],
  },
  // 259164575 (straw-coloured live stems with red and yellow shoots off them), 136871189 (an orange-brown
  // one), 350418658 (grey-tan old wood under red-brown twigs in winter).
  'salix interior': {
    lift: 1.25,
    twig: ['#8c5234', 0.0014, 0.0032],
    looks: [{ sheet: 'smooth', face: ['#b7a77c', '#94835f'], under: '#c6b98e', mark: '#6d5c42' }],
  },
  // 357216792 (red-brown wands in winter, white buds pressed to them), and the last one's old wood.
  'salix exigua': {
    lift: 1.25,
    twig: ['#80655c', 0.0014, 0.0032],
    looks: [{ sheet: 'smooth', face: ['#ab9d80', '#8a7c64'], under: '#bbae90', mark: '#655842' }],
  },
  // 341676603 and 419191264 (tan and grey-brown stems a few millimetres thick, the thinnest red-brown).
  'lonicera dioica': {
    lift: 1.2,
    twig: ['#9a7f5e', 0.0008, 0.0016],
    looks: [{ sheet: 'stem', face: ['#a08868', '#80694f'], under: '#b59c7c', mark: '#5a4636' }],
  },
  // 662838741 (a tan stem in May), 417626925 (purple-brown ones among the leaves), 447737925 (grey-tan in autumn).
  'clematis occidentalis': {
    lift: 1.2,
    twig: ['#7c5648', 0.0008, 0.0015],
    looks: [{ sheet: 'stem', face: ['#a78862', '#87694c'], under: '#c0a27c', mark: '#5f4636' }],
  },
  // 600989605 (purple-red shoots among grey-tan stems that shred), 359406263 (straw-tan ones in spring).
  'clematis ligusticifolia': {
    lift: 1.2,
    twig: ['#8d6a5a', 0.0009, 0.0018],
    looks: [
      { sheet: 'stem', face: ['#a8916c', '#8a7454'], under: '#bfa984', mark: '#62503a' },
      { sheet: 'strips', from: [0.003, 0.0042], face: ['#9c8c74', '#7b6c56'], under: '#a58a66', mark: '#4c4033' },
    ],
  },
  // 253336945 and 346990394 (dark wine-brown canes, straight tan prickles a
  // centimetre or two apart), 474196270 (older ones tan and grey-brown).
  'rosa woodsii': {
    lift: 1.2,
    prickles: { every: 0.0125, from: 0.0014, len: [0.0040, 0.0100], wide: 0.0008, hex: '#a98457' },
    looks: [
      { sheet: 'stem', face: ['#5f262d', '#431d23'], under: '#7d4040', mark: '#a07a66' },
      { sheet: 'strips', from: [0.006, 0.013], face: ['#8d7462', '#6a5446'], under: '#7a4a38', mark: '#34281f' },
    ],
  },
  // 81944195 and 451965850 (a tan-brown cane bristling all over with fine
  // straight prickles, a few millimetres apart), 52070344 (a pink younger one).
  'rosa acicularis': {
    lift: 1.2,
    prickles: { every: 0.0026, from: 0.0010, len: [0.0025, 0.0070], wide: 0.00034, hex: '#b39a72' },
    looks: [
      { sheet: 'stem', face: ['#775747', '#594037'], under: '#8d6a57', mark: '#b59a80' },
      { sheet: 'strips', from: [0.005, 0.011], face: ['#92795f', '#6d5743'], under: '#7f523c', mark: '#372a20' },
    ],
  },
  // 103892973 (a red-brown cane with short bristles).
  'rosa arkansana': {
    lift: 1.2,
    prickles: { every: 0.0034, from: 0.0014, len: [0.0015, 0.0048], wide: 0.00030, hex: '#ab8a63' },
    looks: [{ sheet: 'stem', face: ['#74362f', '#552622'], under: '#8d4f46', mark: '#ad8670' }],
  },
  // 117695541 (a tan cane bristling all over with straight tan prickles, the
  // longest at its joints), 362200545 (an older one, grey-brown under them).
  'ribes lacustre': {
    lift: 1.2,
    prickles: { every: 0.0022, from: 0.0007, len: [0.0024, 0.0080], wide: 0.00040, hex: '#8c5f34', twigs: 0.85 },
    looks: [
      { sheet: 'stem', face: ['#a58c6b', '#83705a'], under: '#b9a184', mark: '#65523f' },
      { sheet: 'strips', from: [0.007, 0.014], face: ['#968777', '#766859'], under: '#a68b6a', mark: '#40352b' },
    ],
  },
  // 255076546 (a pale buff cane, its spines a centimetre long and far apart,
  // brown, with fine bristles between).
  'ribes oxyacanthoides': {
    lift: 1.2,
    prickles: { every: 0.0055, from: 0.0007, len: [0.0020, 0.0100], wide: 0.00048, hex: '#8f5c30', twigs: 0.85 },
    looks: [
      { sheet: 'stem', face: ['#cdb893', '#a68e6e'], under: '#ddcaa8', mark: '#7a6248' },
      { sheet: 'strips', from: [0.006, 0.012], face: ['#8f8274', '#6f6358'], under: '#b7a182', mark: '#3c332b' },
    ],
  },
  // 235573647 (tan twigs of rust wool, the stems below grey, their bark in thin strips), 191027376 (the oldest pale grey).
  'ledum groenlandicum': {
    lift: 1.2,
    twig: ['#a5714a', 0.0016, 0.0034],
    looks: [{ sheet: 'strips', face: ['#9c8c7e', '#7a6b5f'], under: '#a98260', mark: '#40352d' }],
  },
  // 387266168 (grey-brown and furred), 471928087 (dark red-brown young wood in the snow), 473424791 (a brown stem, its bark smooth).
  'vaccinium myrtilloides': {
    lift: 1.2,
    twig: ['#6f4138', 0.0011, 0.0024],
    looks: [{ sheet: 'stem', face: ['#83705f', '#63544a'], under: '#94806c', mark: '#3f342c' }],
  },
  // 626398260 and 602751233 (green ridged stems, winter and summer; the oldest brown at the foot).
  'vaccinium myrtillus': {
    lift: 1.2,
    twig: ['#7b9046', 0.0012, 0.0024],
    looks: [{ sheet: 'stem', face: ['#7d7f48', '#5f5f3a'], under: '#8f8d58', mark: '#45442c' }],
  },
  // 160014048 (crooked grey-brown stems, their bark in long loose shreds), 78862958 (pale felted shoots).
  'artemisia cana': {
    lift: 1.2,
    twig: ['#b4b2a0', 0.0014, 0.0034],
    looks: [{ sheet: 'strips', face: ['#93897b', '#6f6559'], under: '#a68f78', mark: '#3b332b' }],
  },
  // V5.19. 110262286 and 243209617 (dark twisted trunks, their bark in long shreds), 203708804 (pale felted shoots).
  'artemisia tridentata': {
    lift: 1.15,
    twig: ['#b9b7a6', 0.0014, 0.0040],
    looks: [{ sheet: 'strips', face: ['#83796c', '#5c5349'], under: '#94806a', mark: '#2f2822' }],
  },
  // 251213566 (dark brown bare stems in snow, pale grey at the twigs), 618600859.
  'ericameria nauseosa': {
    lift: 1.15,
    twig: ['#b2b1a5', 0.0014, 0.0040],
    looks: [{ sheet: 'strips', face: ['#7d7163', '#574c41'], under: '#8f7a62', mark: '#2f2720' }],
  },
  // 418361662 (thin grey-tan stems from one crown), 461174944 (tan and dry).
  'gutierrezia sarothrae': {
    lift: 1.2,
    twig: ['#a99268', 0.0009, 0.0024],
    looks: [{ sheet: 'stem', face: ['#94815f', '#6e5f48'], under: '#a18d6b', mark: '#4a3f30' }],
  },
  // 243979548 (tan-white wands in winter, grey-brown and shredding at the foot), 375365895.
  'krascheninnikovia lanata': {
    lift: 1.2,
    twig: ['#cfc6b2', 0.0016, 0.0036],
    looks: [{ sheet: 'strips', face: ['#a3978a', '#7f7468'], under: '#b8a892', mark: '#4b4238' }],
  },
  // 583843655 (dark purple-brown stems, paler lines along them), 401451522 (grey twigs), 214012237 (a young one, red-tan).
  'ribes aureum': {
    lift: 1.2,
    twig: ['#86705f', 0.0012, 0.0026],
    looks: [{ sheet: 'strips', face: ['#75676a', '#574b4c'], under: '#8d7466', mark: '#2f2827' }],
  },
  // 341376737 (red-brown twigs going grey), 340197936 (a grey stem), 373614819 (grey-brown trunks, their bark in small scales).
  'crataegus douglasii': {
    lift: 1.25,
    twig: ['#6d5b51', 0.0020, 0.0046],
    looks: [
      { sheet: 'smooth', face: ['#8f8982', '#6f6963'], under: '#a3988d', mark: '#403933' },
      { sheet: 'plates', from: [0.028, 0.055], face: ['#8a847d', '#66605b'], under: '#796c61', mark: '#342d28' },
    ],
  },
  // 407179734 (red-brown stems, shining), 320710816 and 436527640 (this year's grey with down), 154207389 (old wood pale grey).
  'salix brachycarpa': {
    lift: 1.25,
    twig: ['#75655a', 0.0014, 0.0034],
    looks: [{ sheet: 'smooth', face: ['#8d7f76', '#6d5f58'], under: '#9c8d82', mark: '#453b36' }],
  },
  // 372481888 and 499890722 (thin stems silver to silver-tan, smooth), 115121265 and 233820146 (old ones dark grey and shredding).
  'shepherdia argentea': {
    lift: 1.25,
    twig: ['#b6b2ad', 0.0016, 0.0040],
    looks: [
      { sheet: 'smooth', face: ['#a8a4a0', '#8a8682'], under: '#b9b5b0', mark: '#5b5651' },
      { sheet: 'strips', from: [0.014, 0.028], face: ['#827c75', '#5f5a55'], under: '#978c7f', mark: '#38322d' },
    ],
  },
  // 345425200 (grey stems and twigs in winter), 144015653 (a young one, red-brown and rough with pale warts).
  'betula glandulosa': {
    lift: 1.25,
    twig: ['#6f4a3c', 0.0014, 0.0032],
    looks: [{ sheet: 'pores', face: ['#8a817a', '#6b625c'], under: '#94867a', mark: '#c2b6a6' }],
  },
  // 235254401 (a pale grey bole, fine dark creases bowed across it, black eyes
  // under dark limbs), 614564 (the same, its foot dark and broken).
  'populus tremuloides': {
    lift: 1.32,
    twig: ['#6b594c', 0.0050, 0.0140],
    looks: [
      { sheet: 'smooth', face: ['#d2d0c4', '#b4b2a4'], under: '#c9c9ba', mark: '#35312d' },
      { sheet: 'aspen', from: [0.022, 0.050], face: ['#dcdad3', '#bcbab0'], under: '#7d7267', mark: '#26221f' },
    ],
    foot: { sheet: 'old', from: [0.085, 0.150], up: 0.8, face: ['#8d877d', '#5f5850'], under: '#d6d4c9', mark: '#2a2624' },
    brow: '#37322e',
  },
  // 227784665 and 341376827 (a glossy dark red-brown bole that never whitens,
  // with long pale dashes across it: the paper birch's own pattern, in copper).
  'betula occidentalis': {
    lift: 1.25,
    twig: ['#4a3029', 0.0030, 0.0080],
    looks: [
      { sheet: 'pores', face: ['#4e2d27', '#694238'], under: '#825848', mark: '#c2a58b' },
      { sheet: 'paper', from: [0.012, 0.028], face: ['#4a302d', '#634540'], under: '#775248', mark: '#cfb79f' },
    ],
  },
  // The owner: *"Bark and flowers need improvement."* 38559367 (a satin grey
  // bole, dark eye-shaped pores with pale lips across it, lichen), 631776971
  // (a younger one, browner, its pores tan), 2708051 (ringed dark and pale). An
  // old one's foot is dark, its layers lifting (27952475): not drawn, for a tree
  // as tall as is recorded is not yet that thick.
  'prunus pensylvanica': {
    lift: 1.3,
    looks: [
      { sheet: 'pores', face: ['#6a372b', '#88503d'], under: '#9d6a4c', mark: '#d0a077' },
      { sheet: 'lens', from: [0.016, 0.040], face: ['#9d9e9f', '#6b696a'], under: '#d3d0c8', mark: '#2f251f' },
    ],
  },
  // V5.21, an orchard's four. 359754790 (a grey-tan bole, finely rough), 109026542 (small curled tan flakes, orange-brown
  // where one has gone), 111511988 (an old one: grey-brown scales).
  'malus domestica': {
    lift: 1.28,
    twig: ['#6b5248', 0.0026, 0.0062],
    looks: [
      { sheet: 'smooth', face: ['#9b9083', '#7d7267'], under: '#a89a88', mark: '#473e36' },
      { sheet: 'plates', from: [0.030, 0.070], grow: 0.55, face: ['#94897d', '#7d7268'], under: '#8a7560', mark: '#5a4f45' },
    ],
  },
  // 32965558 (dark grey-brown, broken into small upright blocks), 440019436 (pink-tan grey between dark furrows).
  'pyrus communis': {
    lift: 1.28,
    twig: ['#75563f', 0.0026, 0.0060],
    looks: [
      { sheet: 'smooth', face: ['#8f8478', '#6f655b'], under: '#9c8d7c', mark: '#3f362f' },
      { sheet: 'plates', from: [0.030, 0.070], grow: 0.45, face: ['#8f8275', '#6c6056'], under: '#5f4c3e', mark: '#2c241e' },
    ],
  },
  // 533212390 (a young limb: grey, rows of pale pores), 21067119 (upright cracks), 101587381 (an old one, dark and rough).
  'prunus domestica': {
    lift: 1.26,
    twig: ['#6a4a42', 0.0022, 0.0050],
    looks: [
      { sheet: 'pores', face: ['#7f746b', '#645a52'], under: '#97877a', mark: '#b9ab9b' },
      { sheet: 'furrow', from: [0.030, 0.070], face: ['#776c62', '#564d46'], under: '#6b5443', mark: '#251f1b' },
    ],
  },
  // 236055603 (young: tan-grey, pores across), 108992015 (grey-brown, smooth, rust in its upright cracks, rows of pores).
  'prunus cerasus': {
    lift: 1.28,
    twig: ['#75483a', 0.0022, 0.0050],
    looks: [
      { sheet: 'pores', face: ['#8c6b58', '#735645'], under: '#a37e64', mark: '#c9ae92' },
      { sheet: 'lens', from: [0.022, 0.050], face: ['#7f7065', '#5f5249'], under: '#8a573c', mark: '#2f231b' },
    ],
  },
  // 625857260 and 157274970 (limbs and upper trunk in thin orange-tan flakes;
  // the owner clicked #af846e), and an old bole's grey-brown plates, orange in
  // the cracks.
  'pinus banksiana': {
    lift: 1.3,
    twig: ['#8d5f3c', 0.0050, 0.0120],
    looks: [
      { sheet: 'strips', face: ['#b98260', '#95664a'], under: '#cf9670', mark: '#5a3a28' },
      { sheet: 'plates', from: [0.040, 0.090], face: ['#94816f', '#75614f'], under: '#b98058', mark: '#3a2c24' },
    ],
  },
  // 355674335 (tall bare boles in small thin scales, grey-brown and rosy), 180617017 (a shoot rough with the scales of
  // needles gone, tan going to grey).
  'pinus contorta': {
    lift: 1.3,
    twig: ['#a8683c', 0.0050, 0.0120],
    looks: [
      { sheet: 'strips', face: ['#a98a6e', '#866a54'], under: '#c08a62', mark: '#4f3a2c' },
      { sheet: 'plates', from: [0.035, 0.080], face: ['#9a8a7b', '#7b6a5c'], under: '#b37f5c', mark: '#3d2f27' },
    ],
  },
  // 354262321 (a young bole: pale grey and smooth, cracking, rust in the cracks), 580052883 (an old one: dark ridges
  // and long deep furrows, rust where they are freshest), 159545535 (a tan twig).
  'pseudotsuga menziesii': {
    lift: 1.3,
    twig: ['#b08a5c', 0.0040, 0.0100],
    looks: [
      { sheet: 'smooth', face: ['#a09a90', '#837b70'], under: '#a98a6c', mark: '#4a3d33' },
      { sheet: 'furrow', from: [0.060, 0.130], face: ['#8b8279', '#6b6159'], under: '#9a6242', mark: '#33261f' },
    ],
  },
  // 160546039 and 322665353 (smooth pale grey, blistered with pitch, on trunk and limb alike), 588723901 (tan twigs).
  'abies balsamea': {
    lift: 1.3,
    twig: ['#b39a78', 0.0035, 0.0090],
    looks: [
      { sheet: 'smooth', face: ['#a6a79f', '#878880'], under: '#b4b0a3', mark: '#5a5a52' },
    ],
  },
  // 251979013 and 623681413 (a grey bole in thin round scales, warmer beneath).
  'picea glauca': {
    lift: 1.3,
    twig: ['#a37a54', 0.0040, 0.0100],
    looks: [
      { sheet: 'smooth', face: ['#93806e', '#77685a'], under: '#a98f78', mark: '#4a3c31' },
      { sheet: 'plates', from: [0.035, 0.080], face: ['#958c82', '#766d64'], under: '#a57c60', mark: '#3b332c' },
    ],
  },
  // The same, darker and browner: no photograph here shows its bole near.
  'picea mariana': {
    lift: 1.3,
    twig: ['#8f5b3a', 0.0040, 0.0090],
    looks: [
      { sheet: 'smooth', face: ['#806c5b', '#64564a'], under: '#94765f', mark: '#40342b' },
      { sheet: 'plates', from: [0.030, 0.070], face: ['#857a70', '#655c54'], under: '#96694e', mark: '#352d27' },
    ],
  },
  // 341232490 (tan twigs), and its genus's: grey and smooth young, then thin
  // rosy scales.
  'larix laricina': {
    lift: 1.3,
    twig: ['#a5744a', 0.0035, 0.0090],
    looks: [
      { sheet: 'smooth', face: ['#8d7d70', '#72645a'], under: '#a08877', mark: '#44382f' },
      { sheet: 'plates', from: [0.035, 0.080], face: ['#93796a', '#745e52'], under: '#b07e68', mark: '#3c2f28' },
    ],
  },
  // 261953088 (long flat-topped grey ridges that part and join, dark brown
  // between them), 210352395 (the same up a great crotch), 60673620 (a
  // grey-brown twig).
  'ulmus americana': {
    lift: 1.3,
    twig: ['#7a6656', 0.0040, 0.0110],
    looks: [
      { sheet: 'smooth', face: ['#8b8074', '#6f665c'], under: '#9b8d7e', mark: '#40372f' },
      { sheet: 'ridge', from: [0.030, 0.085], face: ['#a59e94', '#786f66'], under: '#5f4d3f', mark: '#251f1a' },
    ],
  },
  // 2757702 and 425051826 (long thick plates, ash grey, rust where one has
  // come away, black in the cracks), 40448957 (limbs rough to their ends).
  'quercus macrocarpa': {
    lift: 1.3,
    twig: ['#857a6e', 0.0045, 0.0100],
    looks: [
      { sheet: 'strips', face: ['#978e82', '#746b61'], under: '#8a7462', mark: '#383029' },
      { sheet: 'ridge', from: [0.035, 0.080], grow: 1.3, face: ['#aca7a0', '#807a72'], under: '#7a5b47', mark: '#262019' },
    ],
  },
  // 241935992 and 206500724 (an old trunk: long blocky ash-grey ridges as deep as a hand, black between them),
  // 651392303 (limbs and young trunks smooth, grey-cream), 38297204 and 490868061 (stout grey-brown twigs).
  'populus deltoides': {
    lift: 1.32,
    twig: ['#8f8778', 0.0050, 0.0130],
    looks: [
      { sheet: 'smooth', face: ['#b0a898', '#908877'], under: '#bdb49f', mark: '#4c443a' },
      { sheet: 'ridge', from: [0.045, 0.110], grow: 1.5, face: ['#aaa49a', '#7f786e'], under: '#7a6553', mark: '#27211c' },
    ],
  },
  // 588919431 (slender trunks, pale cream-grey and smooth for most of their height), 258061752 (pale grey twigs).
  'populus angustifolia': {
    lift: 1.32,
    twig: ['#b7ad9e', 0.0035, 0.0100],
    looks: [
      { sheet: 'smooth', face: ['#c2bcae', '#a19a8c'], under: '#c9c2ae', mark: '#544b40' },
      { sheet: 'furrow', from: [0.070, 0.150], face: ['#b4aea2', '#8d867b'], under: '#86786a', mark: '#2f2924' },
    ],
  },
  // 242824297 (several dark ridged trunks), 170702592 and 509363097 (thin twigs, yellow-brown to orange-brown).
  'salix amygdaloides': {
    lift: 1.28,
    twig: ['#a9834c', 0.0022, 0.0060],
    looks: [
      { sheet: 'smooth', face: ['#9c9077', '#7d725d'], under: '#aa9d80', mark: '#4a4136' },
      { sheet: 'furrow', from: [0.045, 0.100], face: ['#8d8377', '#6b6158'], under: '#7b6451', mark: '#2a231d' },
    ],
  },
  // V5.46. 352606168, 313251937 and 92384540 (flat buff ridges, narrow dark furrows, up all the great limbs), 147455399 (a thinner
  // one, smooth, olive-grey), 664268406 and 166951652 (dark red-brown twigs, shining).
  'salix pentandra': {
    lift: 1.28,
    twig: ['#5e4334', 0.0026, 0.0070],
    looks: [
      { sheet: 'smooth', face: ['#98917c', '#78715f'], under: '#a69c84', mark: '#4a4338' },
      { sheet: 'ridge', from: [0.022, 0.050], face: ['#a39380', '#7b6e60'], under: '#8b745d', mark: '#2e2721' },
    ],
  },
  // 47802719 (a short trunk, narrow grey-brown ridges), 621186559 (green twigs), 353461945 and 604317932 (others under a mauve bloom).
  'acer negundo': {
    lift: 1.28,
    twig: ['#969683', 0.0040, 0.0100],
    looks: [
      { sheet: 'smooth', face: ['#a0987f', '#80785f'], under: '#a9a184', mark: '#4a4336' },
      { sheet: 'furrow', from: [0.045, 0.110], face: ['#9b9084', '#756b60'], under: '#7c6652', mark: '#2b241e' },
    ],
  },
  // V5.39, the town's. 137954140 and 10908474 (close ridges, ash grey, that part and join in a net of narrow diamonds), 6944975
  // (a stout grey-brown twig).
  'fraxinus pennsylvanica': {
    lift: 1.3,
    twig: ['#8d8271', 0.0048, 0.0110],
    looks: [
      { sheet: 'smooth', face: ['#98907f', '#787062'], under: '#a69c8a', mark: '#463e35' },
      { sheet: 'ridge', from: [0.032, 0.080], grow: 0.55, face: ['#a19b91', '#756d64'], under: '#6b5a4c', mark: '#2a241f' },
    ],
  },
  // 35912104 (an old bole, thin grey scales with rust beneath), 96865534 (an orange-tan twig).
  'picea pungens': {
    lift: 1.3,
    twig: ['#a07652', 0.0028, 0.0080],
    looks: [
      { sheet: 'smooth', face: ['#8d8076', '#6f645c'], under: '#a38a76', mark: '#453a31' },
      { sheet: 'plates', from: [0.035, 0.080], face: ['#928a83', '#716860'], under: '#97705a', mark: '#372f29' },
    ],
  },
  // 116139189 and 114954203: bright orange in thin flakes up the trunk and along the limbs, and at the foot grey-brown in deep plates.
  'pinus sylvestris': {
    lift: 1.3,
    twig: ['#a98a5c', 0.0050, 0.0120],
    looks: [
      { sheet: 'strips', face: ['#c99a72', '#a97a55'], under: '#dcae86', mark: '#6b4a35' },
    ],
    foot: { sheet: 'plates', from: [0.050, 0.100], up: 5.5, face: ['#8f8073', '#6a5b50'], under: '#a86a48', mark: '#31261f' },
  },
  // 13250424 (grey-brown scales, rosy beneath), 69880822 (straw-coloured twigs).
  'larix sibirica': {
    lift: 1.3,
    twig: ['#c6a777', 0.0035, 0.0090],
    looks: [
      { sheet: 'smooth', face: ['#98866f', '#7b6a59'], under: '#ad957a', mark: '#4a3d32' },
      { sheet: 'plates', from: [0.035, 0.080], face: ['#948478', '#70625a'], under: '#a8735c', mark: '#382d27' },
    ],
  },
  // 125859274 (orange-brown, grey flakes and lines of pale pores on it), 76450936 (a wine-red twig).
  'malus adstringens': {
    lift: 1.28,
    twig: ['#67403d', 0.0026, 0.0062],
    looks: [
      { sheet: 'smooth', face: ['#91817a', '#73645e'], under: '#a08c80', mark: '#433633' },
      { sheet: 'plates', from: [0.030, 0.070], grow: 0.5, face: ['#90847b', '#766860'], under: '#8c6c58', mark: '#53463f' },
    ],
  },
  'malus baccata': {
    lift: 1.28,
    twig: ['#7c5743', 0.0026, 0.0062],
    looks: [
      { sheet: 'smooth', face: ['#9a8570', '#7d6957'], under: '#ab8d70', mark: '#4c3f34' },
      { sheet: 'plates', from: [0.030, 0.070], grow: 0.5, face: ['#988775', '#7e6b5b'], under: '#a27550', mark: '#55463b' },
    ],
  },
  // 9947162 (a young bole, smooth and lead grey); an old one's long narrow ridges are from its kin: no photograph here is of one near.
  'tilia cordata': {
    lift: 1.3,
    twig: ['#7c5245', 0.0030, 0.0080],
    looks: [
      { sheet: 'smooth', face: ['#8b8a85', '#6e6c68'], under: '#9b968c', mark: '#433f3b' },
      { sheet: 'ridge', from: [0.055, 0.125], grow: 0.6, face: ['#96928b', '#6d6963'], under: '#6a5b4f', mark: '#2b2723' },
    ],
  },
  // 95627296 and 113524318 (green-grey to cream, dark pores and scars), 69006241 (a grey one).
  'populus tremula': {
    lift: 1.32,
    twig: ['#8b7a64', 0.0045, 0.0120],
    looks: [
      { sheet: 'smooth', face: ['#bcbda9', '#9a9c88'], under: '#c4c3b0', mark: '#3a3933' },
      { sheet: 'aspen', from: [0.022, 0.050], face: ['#cccdbc', '#a9ab97'], under: '#7d7767', mark: '#2b2925' },
    ],
    brow: '#3a3731',
  },
  // V5.46, the yards' flowering trees. 336175489 and 690319513 (taupe, pale raised pores across it in rows), 60147149 (a young limb,
  // bronze); 534253114 (a dark smooth bole), 230081899 (greyer); 226881461 and 372861777 (grey, cream dashes in rows), 7211696 (brown
  // twigs); 381863032 (smooth, tan-grey); 349635173, 767250677 and 747859686 (pale grey, short dark pores across). And the Amur
  // Cherry's copper, shining, with short dark dashes and thin shreds that peel sideways (371720385, 371720457, 498217247, 396069398,
  // 360638143, 534131576; an old foot, 763778945).
  'syringa reticulata': {
    lift: 1.28,
    twig: ['#7f6758', 0.0036, 0.0085],
    looks: [
      { sheet: 'pores', face: ['#745a4b', '#5d483d'], under: '#8a6e5b', mark: '#cbb79e' },
      { sheet: 'pores', from: [0.016, 0.040], face: ['#8a7d76', '#6f635d'], under: '#9a8b81', mark: '#c9bbab' },
    ],
  },
  'prunus schubert': {
    lift: 1.22,
    twig: ['#5f4a44', 0.0026, 0.0060],
    looks: [
      { sheet: 'pores', face: ['#5a4740', '#473833'], under: '#705a50', mark: '#a8937f' },
      { sheet: 'pores', from: [0.018, 0.045], face: ['#756d67', '#5b544e'], under: '#877c73', mark: '#a99d8f' },
    ],
  },
  'prunus padus': {
    lift: 1.28,
    twig: ['#67493d', 0.0026, 0.0064],
    looks: [
      { sheet: 'pores', face: ['#6f5446', '#594339'], under: '#866a58', mark: '#c8b299' },
      { sheet: 'pores', from: [0.014, 0.036], face: ['#94918b', '#76736d'], under: '#a6a299', mark: '#d5c8b0' },
    ],
  },
  'prunus maackii': {
    lift: 1.24,
    twig: ['#5f4b43', 0.0030, 0.0080],
    looks: [
      { sheet: 'pores', face: ['#845543', '#624338'], under: '#a06e52', mark: '#cba88a' },
      { sheet: 'paper', from: [0.012, 0.030], face: ['#b67a5d', '#965b46'], under: '#c98f68', mark: '#4d3f37' },
    ],
    foot: { sheet: 'old', from: [0.085, 0.170], up: 0.7, face: ['#7f6c60', '#564840'], under: '#b0704c', mark: '#2b221d' },
    brow: '#574840', curls: { ribbons: 12, rolls: 26, size: [0.012, 0.03, 0.9, 1.3, 0.014, 0.014], from: 0.024, high: 0.95, out: '#cf986c', back: '#b0703f' },
  },
  'acer ginnala': {
    lift: 1.28,
    twig: ['#8a6c5c', 0.0024, 0.0056],
    looks: [{ sheet: 'smooth', face: ['#988c80', '#7a6f64'], under: '#a5988a', mark: '#4c433b' }],
  },
  'sorbus aucuparia': {
    lift: 1.3,
    twig: ['#7d6a5e', 0.0040, 0.0090],
    looks: [
      { sheet: 'pores', face: ['#8b7c71', '#6e6259'], under: '#9c8c7f', mark: '#c6b8a6' },
      { sheet: 'lens', from: [0.018, 0.045], face: ['#a59f98', '#87807a'], under: '#bcb5ac', mark: '#4c443d' },
    ],
  },
  // 422760000 and 75991824 (a young trunk and limbs, smooth, pale grey), 132447241, 392907213 and 733467455 (older ones, pale grey, in
  // rough ridges), 673955257 and 762855643 (silver-grey twigs).
  'aesculus glabra': {
    lift: 1.45,
    twig: ['#9a8f84', 0.0044, 0.0100],
    looks: [
      { sheet: 'smooth', face: ['#aca59b', '#8d857a'], under: '#bab3a8', mark: '#564d44' },
      { sheet: 'ridge', from: [0.060, 0.115], face: ['#bcb6ad', '#9c958b'], under: '#a89d8f', mark: '#5e564c' },
    ],
  },
  // 50770905 (stems smooth and grey, paler where lichen is on them), 261281036 and 389907835 (dark red shoots).
  'acer glabrum': {
    lift: 1.25,
    twig: ['#7d3f42', 0.0022, 0.0050],
    looks: [{ sheet: 'smooth', face: ['#98918a', '#777069'], under: '#a59d92', mark: '#4a423b' }],
  },
  // V5.18. 317422173 and 172126289 (slim red-brown canes with no prickle), 14115563 and 488640869 (older ones, grey-brown,
  // their thin bark coming away).
  'rubus parviflorus': {
    lift: 1.2,
    twig: ['#8a7267', 0.0016, 0.0032],
    looks: [
      { sheet: 'stem', face: ['#836456', '#614a40'], under: '#93745f', mark: '#a98a70' },
      { sheet: 'strips', from: [0.004, 0.009], face: ['#97806c', '#756252'], under: '#8a6450', mark: '#3c2f27' },
    ],
  },
  // 31703355 and 24898749 (stiff grey-tan twigs with small pale pores), 172993934 (old wood weathered silver-grey).
  'rhus aromatica': {
    lift: 1.25,
    twig: ['#94806c', 0.0014, 0.0032],
    looks: [{ sheet: 'pores', face: ['#8f857b', '#6e655d'], under: '#a19589', mark: '#c0b3a4' }],
  },
  // 141256123 and 239252107 (short brown stems, dark and lined where they are old), 630292752 (this year's red in the cold).
  'mahonia repens': {
    lift: 1.2,
    twig: ['#89675a', 0.0016, 0.0030],
    looks: [{ sheet: 'stem', face: ['#806a5c', '#5f4e44'], under: '#9c8270', mark: '#453930' }],
  },
  // 448302325 (smooth, olive-grey, dotted with pale pores), 82337659 and 175472592 (stems grey, the year's shoots red-brown).
  'sorbus scopulina': {
    lift: 1.25,
    twig: ['#75534a', 0.0026, 0.0060],
    looks: [{ sheet: 'pores', face: ['#8f8b7c', '#6c685c'], under: '#a19c8a', mark: '#c9c1ac' }],
  },
  // 41864569 and 8377177 (dark grey-brown stems and twigs).
  'endotropis alnifolia': {
    lift: 1.2,
    twig: ['#6f6055', 0.0016, 0.0034],
    looks: [{ sheet: 'pores', face: ['#7a736c', '#585149'], under: '#8d847a', mark: '#a99d8d' }],
  },
  // 92781087 (slim red-brown stems), the only photograph of one.
  'spiraea betulifolia': {
    lift: 1.2,
    twig: ['#7d594b', 0.0010, 0.0020],
    looks: [{ sheet: 'stem', face: ['#7f5a4a', '#5f4439'], under: '#977060', mark: '#3c2b24' }],
  },
  // 475491550 (a tangle of grey twigs, their ends red-brown and orange), 206763793.
  'vaccinium uliginosum': {
    lift: 1.2,
    twig: ['#7d665c', 0.0010, 0.0021],
    looks: [{ sheet: 'stem', face: ['#7c7170', '#5c5353'], under: '#968a84', mark: '#40372f' }],
  },
  // 665469095 and 705281308 (red-brown twigs, four fine ridges down each).
  'paxistima myrsinites': {
    lift: 1.2,
    twig: ['#77554a', 0.0010, 0.0020],
    looks: [{ sheet: 'stem', face: ['#77604f', '#57463b'], under: '#8f7460', mark: '#382c25' }],
  },
  // The owner clicked #ba8669: red-brown, thin, coming off in long shreds.
  'juniperus communis': {
    lift: 1.2,
    twig: ['#b08a58', 0.0025, 0.0060],
    looks: [{ sheet: 'strips', face: ['#b07f63', '#8a5f49'], under: '#c08d70', mark: '#4a3226' }],
  },
  // 112894772 and 630243545 (old limbs grey, in long shreds).
  'juniperus horizontalis': {
    lift: 1.2,
    twig: ['#8a6a4a', 0.0020, 0.0050],
    looks: [{ sheet: 'strips', face: ['#a08873', '#7f6a59'], under: '#a8785c', mark: '#46382d' }],
  },
  // 630238520 (a grey-brown bole in long shreds, seen between the limbs), 359531306 (red-brown twigs in winter).
  'juniperus scopulorum': {
    lift: 1.2,
    twig: ['#8a6a4a', 0.0020, 0.0050],
    looks: [{ sheet: 'strips', face: ['#9c7f6a', '#785c4a'], under: '#a9745a', mark: '#40302a' }],
  },
};
for (const k in WOODY_BARKS) WOODY_BARKS[k].key = k;

// A plant's own bark, or null: a species with none here, one marked `by_rule`,
// or a body with no place on its stems to look one up by.
function woodyBarkFor(p) {
  if (!p || p.by_rule || STYLISED) return null;
  return WOODY_BARKS[(p.species || '').toLowerCase()] || null;
}

// ── what stands off it ──────────────────────────────────────────────────────

// A point on a trunk's face: `turn` round it, `y` up it (metres), `off` metres
// out from the bark.
function _wbOn(tr, turn, y, off) {
  const t = Math.max(0, Math.min(1, (y - tr.y0) / Math.max(1e-3, tr.y1 - tr.y0))), c = _crAt(tr.pts, t);
  const r = _crWide(tr, t) + off;
  return [c[0] + Math.cos(turn) * r, c[1], c[2] + Math.sin(turn) * r];
}

// A strip of quads through pairs of points (`a[i]`, `b[i]`), its own colour
// (`tone(i)` darkens or lightens it along) and not the bark's, facing out
// from the trunk, or in with `back`. `wood` is how thick the trunk is there
// against how thick it must be to carry the thing at all, and is written
// below nothing: the shader (02f-bark.js) then paints no bark on it, and
// folds it away on a tree of this shape that is still too thin.
function _wbStrip(B, a, b, hex, back, wood, tone) {
  const base = B.pos.length / 3, c = new THREE.Color(hex), n = a.length;
  for (let i = 0; i < n; i++) {
    const k = tone ? tone(i / (n - 1)) : 1;
    for (const q of [a[i], b[i]]) {
      B.pos.push(q[0], q[1], q[2]); B.col.push(c.r * k, c.g * k, c.b * k); B.wd.push(1, 0, 0, -wood);
    }
  }
  for (let i = 0; i < n - 1; i++) {
    const p = base + i * 2;
    if (back) B.idx.push(p, p + 2, p + 1, p + 1, p + 2, p + 3); else B.idx.push(p, p + 1, p + 2, p + 1, p + 3, p + 2);
  }
}

// A slip of paper come away from the bole at `turn` and `y`: `run` metres
// along the face, lifting, then rolled back on itself by `roll` radians at
// `rad`, so its under face is what shows. `tall` high, its edges ragged.
function _wbPeel(B, tr, turn, y, way, tall, run, roll, rad, K, rnd) {
  const top = [], low = [], rT = _crWide(tr, y / tr.y1), wood = rT / K.from;
  let x = 0, out = 0.001, dir = 0.06;
  for (let s = 0; s <= 7; s++) {
    // (A torn tongue: widest a little out from where it still holds.)
    const w = tall * 0.5 * (s ? 1 - 0.75 * Math.pow(s / 7, 1.4) : 0.8) * (0.8 + 0.4 * rnd()), up = tall * (0.16 * (rnd() - 0.5) - 0.12 * s / 7);
    top.push(_wbOn(tr, turn + way * x / rT, y + up + w, out)); low.push(_wbOn(tr, turn + way * x / rT, y + up - w, out));
    const step = s < 2 ? run / 2 : rad * roll / 5;
    dir += s < 2 ? 0.16 : roll / 5;
    x += Math.cos(dir) * step; out += Math.sin(dir) * step;
  }
  _wbStrip(B, top, low, K.out, way > 0, wood, (k) => 0.8 + 0.2 * Math.min(1, 2 * k));
  _wbStrip(B, top, low, K.back, way < 0, wood, (k) => 0.62 + 0.38 * k);
}

// What a bark adds to its tree: over each limb a dark brow, its two arms
// hanging down either side of it, wider on a thicker limb; and on a bole that
// has turned to paper, ribbons and rolls of it that have come away along one
// side. `rnd` is its own, so the crown above is the one the tree had without
// it. The angle a limb leaves at and a point's turn round its trunk are one
// angle here (03e-crowns.js _crLimbs).
function woodyBarkAdds(G, trunks, bark, rnd) {
  const B = G.S;
  if (bark.brow) {
    for (const j of G.joints) {
      const rT = _crWide(j.tr, j.t);
      if (j.r < 0.006) continue;
      const y = j.tr.y0 + (j.tr.y1 - j.tr.y0) * j.t, reach = Math.min(1.25 * rT, 1.3 * j.r + 0.02 + 0.03 * rnd());
      const fall = reach * (0.75 + 0.5 * rnd()), thick = 0.5 * j.r + 0.008 + 0.006 * rnd(), top = [], low = [];
      const n = j.r > 0.045 ? 3 : 2;                  // (fewer faces to all but the largest limbs)
      for (let i = -n; i <= n; i++) {
        const k = i / n, x = k * reach, drop = fall * Math.pow(Math.abs(k), 1.4), w = thick * (1 - 0.82 * Math.abs(k));
        const yy = y + 1.05 * j.r + thick * 0.4 - drop, turn = j.a + x / Math.max(0.01, rT);
        top.push(_wbOn(j.tr, turn, yy + w, 0.02 * rT + 0.002)); low.push(_wbOn(j.tr, turn, yy - w * 0.9, 0.02 * rT + 0.002));
      }
      _wbStrip(B, top, low, bark.brow, true, rT / 0.022);
    }
  }
  if (bark.curls) {
    const K = bark.curls;
    for (const tr of trunks) {
      if (tr.y0 > 0.01) continue;
      const high = Math.min(6, (K.high || 0.45) * (tr.y1 - tr.y0)), n = K.ribbons + K.rolls;
      const W = K.size || [0.05, 0.11, 3.4, 2, 0.008, 0.007];       // a roll's: how tall, how far round, its radius, each [least, and as much again]
      for (let i = 0; i < n; i++) {
        const big = i < K.rolls, y = 0.3 + (high - 0.3) * Math.pow(((i * 0.618) % 1) * 0.9 + 0.1 * rnd(), 1.25);
        const way = rnd() < 0.5 ? -1 : 1, turn = rnd() * 6.283;
        if (big) _wbPeel(B, tr, turn, y, way, W[0] + W[1] * rnd(), 0.02 + 0.03 * rnd(), W[2] + W[3] * rnd(), W[4] + W[5] * rnd(), K, rnd);
        else _wbPeel(B, tr, turn, y, way, 0.006 + 0.012 * rnd(), 0.018 + 0.035 * rnd(), 1.8 + 2.6 * rnd(), 0.006 + 0.006 * rnd(), K, rnd);
      }
    }
  }
}

// Its prickles, on wood no thinner than `from`: a comb along each length of
// cane (02f-bark.js woodComb), which the shader cuts into them.
function woodyPrickles(G, K) {
  let far = 0;
  for (const q of G.canes) {
    if (q.ra < K.from) continue;
    woodComb(G.S, q.a, q.b, q.ra, q.rb, far);
    far += _lbLen(q.b[0] - q.a[0], q.b[1] - q.a[1], q.b[2] - q.a[2]);
  }
}

const _WB_MADE = new Map();

// The material a body's wood wears (03d-woody.js, 04-quality.js). Geometry
// that does not say where it is on its stems (a baked tree, the plain
// procedural one) keeps its class's old lookup.
function woodSpec(p, cls) { return woodyBarkFor(p) || BARK_LOOKS[cls] || BARK_LOOKS.furrowed; }
function woodMaterial(p, cls, geo, vc) {
  if (!geo || !geo.getAttribute('aWood')) return surfaceMaterial(MAT_PRESETS.bark, cls, vc);
  const spec = woodSpec(p, cls);
  let mat = _WB_MADE.get(spec.key);
  if (!mat) {
    mat = plantMaterial(Object.assign({}, MAT_PRESETS.bark, { vertexColors: true, wood: spec }));
    // A twig thinner than a pixel covers its own share of it (02f-bark.js), and
    // what the picture holds behind it stays whole: its own alpha is not written.
    mat.alphaToCoverage = true;
    mat.blending = THREE.CustomBlending;
    mat.blendSrc = THREE.OneFactor; mat.blendDst = THREE.ZeroFactor;
    mat.blendSrcAlpha = THREE.ZeroFactor; mat.blendDstAlpha = THREE.OneFactor;
    mat.onBeforeRender = (r) => {
      const to = r.getRenderTarget();
      BARK_VIEW.value = to ? to.height : r.domElement.height;
    };
    _WB_MADE.set(spec.key, mat);
  }
  return mat;
}

// The colour its instances carry: white where the bark brings its own, and
// the plant's one recorded colour where a class multiplies it.
function woodColour(p, geo, fallback) {
  return geo && geo.getAttribute('aWood') && woodyBarkFor(p) ? '#ffffff' : fallback;
}

// The end of a body's key (03d-woody.js woodyKeyFor, 03e-crowns.js
// crownKeyFor), so one drawn by rule never shares the body of one that has its
// own bark, brows and prickles.
function woodyBarkKey(p) { return woodyBarkFor(p) ? '|bark' : ''; }

window.WOODY_BARKS = WOODY_BARKS;
window.woodyBarkFor = woodyBarkFor;
window.woodyBarkKey = woodyBarkKey;
window.woodyBarkAdds = woodyBarkAdds;
window.woodyPrickles = woodyPrickles;

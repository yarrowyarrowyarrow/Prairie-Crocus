// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Bells, tubes and berries in the leaf axils, made by hand: the two
//    snowberries and the Bracted Honeysuckle (V4.68, F369) ───────────────────
//
// A shrub here is the body the app grows for it (03d-woody.js). This is the one
// part its model sets on that body's shoot ends (22k-woodyparts.js), through
// its year: **the end of a shoot with what sits at it and in the axils of its
// last leaves**. Built on 15j-byhand.js's pen from photographs (iNaturalist
// photo ids).
//
// **The Common Snowberry**, *Symphoricarpos albus*. The owner: *"The outside of
// the flower petal is pink whereas the inside is white. Not all clusters of
// berries look the same."*
//   * in flower (22872785, 21409592, 40205082, 219017687): a bell 6 mm long and
//     nearly as wide, on a small green flask with a calyx of five teeth. It
//     swells fast from a dark rose foot, fuller on one side, and parts for its
//     last two fifths into five round lobes; pale pink streaked rose outside,
//     palest at the edges, and white and hairy within round five amber heads.
//     Among the bells sit round dusty-red buds with their lobes folded over one
//     another, down to the size of a pinhead. A spike of four to eight at the
//     shoot's end and shorter ones in the axils below it, hanging and facing
//     every way, a few open at a time;
//   * in its last month (148965971, 40205082): green fruit with its calyx on it
//     for a crown and the empty cups of flowers that set none at the spike's
//     foot, and one to three last bells and buds at its tip;
//   * in fruit (41394, 243742110, 429186446, 436546401): waxy white, 7 to 14 mm,
//     two or three sizes in one knot and flat where they press, each with a dark
//     eye. One berry on a bent stalk; a pair; a tight knot of five; a string of
//     small groups down the last nodes; a bunch of eight. About 45 clusters to a
//     face of the shrub 0.6 by 0.8 m;
//   * in winter (619629103, 243742110, 113240756): fewer, still white and dented,
//     with the dark flasks of the flowers that set nothing beside them; then, by
//     the end, cream and tan with brown-black blotches.
//
// **The Bracted Honeysuckle**, *Lonicera involucrata*. The owner: *"The flowers are
// more complex than the current ones reflect. The fruits have coloured petals
// around it."* One head through its year, one or two to a leaf's axil at the
// shoot's end and the node below, on a stalk of 2 to 3 cm:
//   * in flower (249312756, 677166766): two yellow tubes side by side, 12 mm
//     clear of what holds them and ribbed down their length, 4 mm wide where they
//     leave it and 5 at the mouth, five short lobes a little turned out, a style
//     3 mm out of the mouth with an olive knob on it. They hang from a cup of two
//     pairs of leafy bracts: the inner close round the tubes' feet, the outer
//     winged out, 13 by 8 mm, green edged with brown. The stalk is arched, and
//     thickens to the head;
//   * in July (718294007, 181757474): the bracts have gone wine red from their
//     edges in. The last tube hangs in some, others are a cup of two yellow-green
//     berries, and a few are ripe;
//   * in fruit (53021406, 29855, 397181360, 106729239): two shining black berries
//     8 to 9 mm, touching, before four broad red bracts bent back behind them, some
//     as a cup and some right over like wings, their edges ruffled, one now and
//     then faded to tan-pink. Some heads have one berry left or none. About 120
//     heads to a square metre of a bush's face, all through its depth;
//   * after (450890650, 53021406, 172128465): the bracts dry on the same stalks to a
//     crumpled lump of 10 to 12 mm, rolled, twisted, brown and then black, weathered
//     grey in patches, two to a node or one, on the bare twig all winter.
//   Each head is given the leaf it stands in the axil of: a branch's own leaves
//   are on its picture's shoots, and from a hand's breadth the heads stood on a
//   bare stick before it. The catalogue recorded it red in flower until V5.08: the
//   photographs show yellow tubes, and the red is the bracts'. It records it in flower and in
//   fruit in July, and both are there.
//
// **The Western Snowberry**, *Symphoricarpos occidentalis*, the common one's kin,
// and a row of its table. Its flower opens wide where the other's hangs shut, its
// clusters are tighter, and its berries smaller, duller and black by midwinter:
//   * in flower (216120853, 46575587, 225817422): a bell 9 mm long, cut past its
//     middle into five narrow round-ended lobes that roll back; blush outside, white
//     and hairy within, five tan heads 2 to 4 mm out of the mouth on white threads.
//     Eight open and eight in bud, rose or cream tipped with pink, crowd a spike of
//     2.5 cm in one leaf's axil and stand out from it on every side;
//   * in July (225817422, 82982314): as many open still; the withered ones hang on
//     among them as rust-brown shreds, over empty green cups and the first fruit;
//   * in fruit (449543868): fourteen round berries of 5 to 7 mm in one pack along
//     the twig at a node, three or four at the next, dull white with a dark dot;
//   * in winter (126142931, 357607942, 61594543): the same knots, of five to
//     twelve, the upper two 15 to 20 mm apart, gone dark purple-brown and then
//     black, shrunk in folds along their length, each with a tan beak of what was
//     its flower.
//
// Estimates, stated (P9): what share of a shrub's shoots carries a cluster, how
// much of its fruit is left by midwinter and by March (four fifths and just over
// half of what a cluster held, on fewer clusters), and every colour, read by eye
// off the photographs and the owner's clicks. Making them changed none of the
// catalogue's own flower and fruit colours.

(function () {
  // What differs from kind to kind. len, wid: the box a shoot's end is built in
  // (m); back: how much of `len` lies behind the end; gap: from one pair of
  // leaves to the next (m); twig: the shoot's own radius (m). (The western
  // snowberry's side shoots are 3 cm long, and a cluster that reaches out of the
  // picture of its branch's end is left off it: its `back` and `gap` are what fits.)
  // carry: by stage [share of the shrub's shoot ends that carry a part, the most
  // of them, the share of the other shoots in a crown's picture that do]; bare:
  // the same once the leaves are off, when it is a twig's end and there are fewer.
  // spike: a cluster in flower: its bare foot, from one flower to the next, its
  // stalk (m), and how far a flower turns to hang (0 to 1). nod: how far the
  // cluster's own stalk does.
  // bell: the flower. long (m); then by its length [how far along, radius]: tube,
  // the whole part, and lobe, the five free ones; wide: how much of its fifth of
  // the ring a lobe fills from its foot to its tip; full: how much fuller one side
  // is; hair: hairs across the mouth; heads: where the anthers are, by its length;
  // anther: [length, radius] (m) of one that stands out of the mouth on a white
  // thread; blunt: its lobes are round-ended in the lighter build too, and far: that
  // build's rings, foot to lobes.
  // ovary, bud, young: [length, radius] (m) of the flask under a flower, of a bud
  // and of a green fruit. berry: a ripe one's radius (m); press: how near two
  // stand by their radii together; dot: its eye by its radius; deep: how much
  // darker it is where they meet; clear: the light it lets through; far: how many
  // sides and rings in the lighter build; folds: how many run its length by the end
  // of winter, when it keeps its flower's `beak` and goes to `old` and `black`.
  // like: the kind whose numbers it has where its own row says nothing.
  // bloom, past, set: what each variant carries (their own notes below).
  // heads: the same for the honeysuckle, whose part is `buildHeads`: [node back from
  // the end, side of the shoot, what is there]. stem: a head's stalk, least and most
  // (m); lean: how far off the shoot it starts (radians); leaf: the leaf at its foot,
  // [length, width (m), and its red, green and blue by the plant's own for the month];
  // dry: its bracts are kept after the berries. Its bell is ribbed (ridge), its
  // heads stand at its mouth ([how far along, how far out]) and its style out of
  // it: style, [how far, by its length; how thick; the knob on it (m)].
  // left: how much of the fruit is left, how large and how dented, while held and
  // by the end; fade: how far through the held months the second begins.
  const KINDS = {
    'symphoricarpos albus': {
      len: 0.086, wid: 0.06, spread: 1, back: 0.6, variants: 6, gap: 0.015, tile: 160,
      twig: 0.00055, nod: 0.45,
      spike: { foot: 0.002, step: 0.0012, stalk: 0.0024, hang: 0.55 },
      bell: { long: 0.0064, tube: [[0, 0.15], [0.06, 0.32], [0.2, 0.46], [0.52, 0.5]], lobe: [[0.69, 0.5], [0.88, 0.505], [1, 0.54]], wide: [1, 1.02, 0.86, 0.46], full: 0.09, hair: 9, heads: [0.44, 0.22], blunt: true, far: [[0.2, 0.47], [0.6, 0.52]] },
      ovary: [0.0027, 0.0011], bud: [0.0045, 0.0022], young: [0.0049, 0.0018],
      // By variant: what its end carries and what its axils do ([node back from the end, side, what]).
      bloom: [['BbBBbbo', [[1, 1, 'Bbo'], [1, -1, 'Bb'], [2, 1, 'bo']]],
              ['BBbbo', [[1, -1, 'Bbo'], [2, 1, 'bb']]],
              ['BBBbbboo', [[1, 1, 'bo'], [1, -1, 'Bo'], [3, -1, 'Bb']]],
              ['bBbbo', [[1, 1, 'BBbo'], [2, -1, 'Bbo']]],
              ['BBbBbbo', [[2, 1, 'Bb'], [2, -1, 'bbo']]],
              ['Bbbo', [[1, 1, 'Bbo'], [1, -1, 'BBb'], [2, 1, 'Bb'], [2, -1, 'o']]]],
      past: [['ggcgBbo', [[1, 1, 'ggcBb'], [2, -1, 'gcc']]],
             ['gggccBb', [[1, -1, 'gcb'], [2, 1, 'gg']]],
             ['gcgcBBbo', [[1, 1, 'gcc'], [3, -1, 'ggcb']]],
             ['ggccb', [[1, 1, 'gcgBb'], [1, -1, 'gcB'], [2, 1, 'gg']]],
             ['gggcgcbo', [[2, 1, 'gcb'], [2, -1, 'gB']]],
             ['gcBb', [[1, 1, 'ggcc'], [2, -1, 'gcgb']]]],
      // Its berries: how large each is by `berry`, the end's first and then the axils' ([node, side, stalk (m), sizes]).
      set: [[[1.12, 1, 1.05, 0.86, 0.7], [[2, 1, 0.006, [0.72]]]],
            [[1.22, 0.8], []],
            [[1, 0.92, 0.74, 0.95], [[1, 1, 0.004, [0.9, 0.7]], [3, -1, 0.013, [0.95]], [3, 1, 0.011, [0.86, 0.7, 0.6]]]],
            [[1.3], [[2, -1, 0.008, [0.72]]]],
            [[1.05, 0.95, 1.1, 0.8, 0.98, 0.72, 0.9, 0.62], []],
            [[1.08, 0.95, 0.8], [[2, 1, 0.005, [1, 0.86, 0.95]], [3, -1, 0.012, [0.8]]]]],
      berry: 0.0054, press: 0.82, dot: 0.13, deep: 0.5, clear: 0.15,
      // How much of its fruit is left, and how small and how dented it has gone, while it is held and by the end.
      left: { held: [0.8, 0.94, 0.1], rest: [0.55, 0.86, 0.2] }, fade: 0.6,
      carry: { bud: [0.5, 700, 0.5], flower: [0.5, 820, 0.75], late: [0.5, 820, 0.75], turn: [0.35, 620, 0.25], fruit: [0.35, 620, 0.25] },
      bare: { fruit: [0.55, 300, 0], held: [0.42, 240, 0], rest: [0.3, 170, 0] },
      twigs: '#8d6048', stalk: '#8fa861', stalk1: '#7a3a34', wood: '#8a7763',
      out: '#eab4c8', rose: '#d0608e', foot: '#8e2f52', edge: '#f7dfe7', within: '#fbf8f7', throat: '#f1e3e0', anther: '#c98a3c', hairs: '#ffffff',
      shut: '#b04c62', shut1: '#cf8e95', tiny: '#a9a05a', ovary0: '#a5c465', flush: '#a06a8a', calyx: '#cfd9a0', set0: '#a9c77c', cupped: '#8d8a5a',
      ripe: '#edf0ea', under: '#dfe4d0', shade: '#8d9a9c', eye: '#6f5058', unripe: '#c3d49a', old: '#ecdfb4', blotch: '#6b4a26', black: '#2e2220', flask: '#5a3a48',
    },
    'symphoricarpos occidentalis': {
      like: 'symphoricarpos albus',
      len: 0.08, wid: 0.08, back: 0.42, gap: 0.015, tile: 192,
      twig: 0.0006, nod: 0.25,
      spike: { foot: 0.0022, step: 0.00112, stalk: 0.0024, hang: 0.18 },
      bell: { long: 0.0088, tube: [[0, 0.1], [0.06, 0.21], [0.24, 0.3], [0.48, 0.34]], lobe: [[0.66, 0.42], [0.82, 0.55], [0.88, 0.7]], wide: [1, 1, 0.96, 0.5], full: 0.05, hair: 11, blunt: true,
              heads: [1.08, 0.3], anther: [0.0021, 0.00042], style: [0.16, 0.00016, 0.0005] },
      ovary: [0.0025, 0.0011], bud: [0.0053, 0.0021], young: [0.005, 0.0019],
      bloom: [['BBbBBbBbboo', [[1, 1, 'BBbBbbo'], [1, -1, 'BbBbo']]],
              ['BBBbbo', [[1, 1, 'BBbBBbBbboo'], [2, -1, 'BBbb']]],
              ['BbBBbBBbbboo', [[1, -1, 'BBbBboo'], [2, 1, 'bbo']]],
              ['bBbbo', [[1, 1, 'BBBbBBbbboo'], [1, -1, 'BBbbo']]],
              ['BBbBBbbo', [[1, 1, 'BbBbo'], [1, -1, 'bBbo'], [2, 1, 'Bbo']]],
              ['BbBbo', [[1, -1, 'BBBbBboo'], [2, 1, 'BBbbo'], [2, -1, 'bo']]]],
      past: [['gcgwBwBBbo', [[1, 1, 'gcwBBwb'], [1, -1, 'gcgwB']]],
             ['cgwBBb', [[1, 1, 'gcgwwBBwBb'], [2, -1, 'gccgB']]],
             ['gccgwBBwBb', [[1, -1, 'gcwgBBwb'], [2, 1, 'ggw']]],
             ['cgwBb', [[1, 1, 'gcgcwBBwBb'], [1, -1, 'gcwBB']]],
             ['gcgwwBBb', [[1, 1, 'gcwBBb'], [1, -1, 'cgwB'], [2, 1, 'gcw']]],
             ['gcwBBb', [[1, -1, 'ggcgwBBwb'], [2, 1, 'gcgwB'], [2, -1, 'gc']]]],
      set: [[[0.9, 0.8, 0.95], [[1, 1, 0.0015, [1, 0.85, 1.05, 0.75, 0.95, 0.8, 0.9, 1, 0.7, 0.85, 0.75, 0.9]], [1, -1, 0.0015, [0.85, 0.75]]]],
            [[0.8, 1, 0.9], [[1, 1, 0.002, [1, 0.85, 1.1, 0.9, 0.75, 0.95, 0.8]], [2, -1, 0.0015, [1, 0.9, 0.8]]]],
            [[1.05, 0.9, 1, 0.8, 0.95, 0.75, 1, 0.85, 0.7, 0.9, 0.8], [[1, -1, 0.002, [0.95, 0.8, 0.85]]]],
            [[], [[1, 1, 0.0015, [1, 1.1, 0.85, 0.95, 0.75, 1, 0.8, 0.9, 0.7]], [1, -1, 0.0015, [0.9, 1, 0.8, 1.05, 0.9]]]],
            [[1, 0.85, 0.9], [[2, 1, 0.002, [1.05, 0.9, 0.8, 1, 0.85, 0.95, 0.75, 0.9, 0.8, 1, 0.7, 0.85, 0.9]]]],
            [[1, 0.8, 0.9, 1.05, 0.75], [[1, 1, 0.0015, [0.9, 1, 0.8]], [2, 1, 0.0015, [1.05, 0.85, 0.95, 0.8, 1]]]]],
      berry: 0.0032, far: [5, 3], press: 0.86, dot: 0.16, deep: 0.5, clear: 0.12,
      left: { held: [0.95, 0.96, 0.12], rest: [0.75, 0.95, 0.24] }, fade: 0.1, folds: 5,
      carry: { bud: [0.55, 700, 0.55], flower: [0.6, 780, 0.7], late: [0.6, 780, 0.7], turn: [0.45, 560, 0.4], fruit: [0.45, 560, 0.4] },
      bare: { fruit: [0.6, 320, 0], held: [0.6, 330, 0], rest: [0.5, 280, 0] },
      twigs: '#a58a6e', stalk: '#9aa86c', stalk1: '#8a6a50', wood: '#6e5a4c',
      out: '#f1dee4', rose: '#dc9db3', foot: '#d6b09c', edge: '#f9f1f4', within: '#fcf9f9', throat: '#f4eee6', anther: '#c9ac72', knob: '#b9bf4e', withered: '#8a4a28', withered1: '#5e3018',
      shut: '#c2466c', shut1: '#e6a6ba', tiny: '#a8707e', ovary0: '#a9bd7c', set0: '#b4c088', cupped: '#a3ad74',
      ripe: '#dfdcd0', under: '#cdc9b4', shade: '#7f7b6e', eye: '#5a4644', unripe: '#bccb98', old: '#4a3034', blotch: '#2a191c', black: '#1d1214', beak: '#7d6146',
    },
    'lonicera involucrata': {
      len: 0.106, wid: 0.16, spread: 1, back: 0.566, variants: 6, gap: 0.036, tile: 224, dry: true, leaf: [0.074, 0.035, 1.5, 1.03, 1.1],
      twig: 0.0009, lean: 1.12,
      // By variant, its heads: [node back from the end, side, what].
      heads: {
        bloom: [[[1, 1, 'F'], [1, -1, 'F'], [0, 1, 'F']],
                [[1, 1, 'F'], [1, 1, 'f'], [0, -1, 'F']],
                [[1, -1, 'F'], [0, 1, 'F'], [0, -1, 'f']],
                [[1, 1, 'F'], [1, -1, 'f'], [0, 1, 'F'], [0, -1, 'F']],
                [[1, 1, 'F'], [1, -1, 'F']],
                [[0, 1, 'F'], [0, -1, 'F'], [1, -1, 'F']]],
        past: [[[1, 1, 'U'], [1, -1, 'L'], [0, 1, 'L']],
               [[1, 1, 'U'], [1, 1, 'U'], [0, -1, 'L']],
               [[1, -1, 'R'], [0, 1, 'U'], [0, -1, 'L']],
               [[1, 1, 'U'], [1, -1, 'U'], [0, 1, 'L'], [0, -1, 'U']],
               [[1, 1, 'R'], [1, -1, 'U']],
               [[0, 1, 'L'], [0, -1, 'U'], [1, -1, 'U']]],
        set: [[[1, 1, 'R'], [1, -1, 'R'], [0, 1, 'R']],
              [[1, 1, 'R'], [1, 1, 'R'], [0, -1, 'N']],
              [[1, -1, 'R'], [0, 1, 'R'], [0, -1, 'r']],
              [[1, 1, 'R'], [1, -1, 'N'], [0, 1, 'R'], [0, -1, 'R']],
              [[1, 1, 'N'], [1, -1, 'R']],
              [[0, 1, 'R'], [0, -1, 'R'], [1, -1, 'W']]],
        gone: [[[1, 1, 'W'], [1, 1, 'D']],
               [[1, 1, 'D'], [0, -1, 'W']],
               [[1, -1, 'D']],
               [[1, 1, 'W'], [1, -1, 'D'], [0, 1, 'D']],
               [[1, 1, 'D'], [1, 1, 'D']],
               [[0, 1, 'W'], [0, -1, 'D']]],
      },
      stem: [0.021, 0.028],
      bell: { long: 0.0138, tube: [[0, 0.1], [0.07, 0.138], [0.34, 0.142], [0.62, 0.17], [0.84, 0.196]], lobe: [[0.9, 0.206], [0.96, 0.225], [1, 0.25]], wide: [1, 0.96, 0.78, 0.36],
              full: 0.012, ridge: 0.06, hair: 0, heads: [0.88, 0.09], style: [0.26, 0.00021, 0.0009] },
      berry: 0.0045, dot: 0.17, deep: 0.3, clear: 0.05,
      carry: { bud: [0.7, 480, 0.5], flower: [0.8, 560, 0.7], late: [0.8, 560, 0.7], fruit: [0.8, 560, 0.7], rest: [0.6, 420, 0.45] },
      bare: { rest: [0.5, 130, 0] },
      twigs: '#86705a', wood: '#8a6a4a', stalk: '#90a45a', stalk1: '#6a2f34', wood1: '#54382f',
      out: '#e6b424', rose: '#d6951c', foot: '#c4ab38', edge: '#eec63a', within: '#eabf38', throat: '#d49a24', anther: '#d8b44a', knob: '#5a662c', shut: '#c3bd45', shut1: '#dcb93a',
      leafy: '#8ea94c', leafy1: '#75883f', rim: '#7a5a42',
      red: '#ad3b47', red1: '#862f3a', deep1: '#561a23', rim1: '#c4606a', pale: '#c08078',
      wine: '#63463a', wine1: '#44262a', black: '#211f21', grey: '#9c9184',
      ripe: '#17171c', under: '#0e0e12', shade: '#050506', sky: '#5b6278', glint: '#eef1f5', eye: '#0a0a0c', ring: '#54505e', unripe: '#a9b04a', unripe1: '#8a9a44', dull: '#7f7f42',
    },
  };
  // What is not said of a kind that is `like` another is that one's.
  for (const key in KINDS) if (KINDS[key].like) KINDS[key] = Object.assign({}, KINDS[KINDS[key].like], KINDS[key]);
  let T = KINDS['symphoricarpos albus'];       // the kind being built

  function colours() {
    if (!T.C) {
      T.C = {};
      for (const name in T) if (typeof T[name] === 'string' && T[name][0] === '#') T.C[name] = handRgb(T[name]);
    }
    return T.C;
  }

  // The way the ground lies from a shoot that leans as most of them do.
  const DOWN = [0, -0.5, -0.866];

  // ── small shapes ──────────────────────────────────────────────────────────
  // A bead of six triangles: a small bud, a flask, an anther.
  function bead(part, o, ax, len, rad, c0, c1) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), at = part.pos.length / 3, mid = _hdAdd(o, _hdMul(ax, len * 0.5));
    _hdVert(part, o, c0, 9, 0);
    for (let j = 0; j < 3; j++) {
      _hdVert(part, _hdAdd(mid, _hdAdd(_hdMul(U, rad * Math.cos(j * 2.0944)), _hdMul(V, rad * Math.sin(j * 2.0944)))), c1 || c0, 9, 0);
    }
    _hdVert(part, _hdAdd(o, _hdMul(ax, len)), c1 || c0, 9, 0);
    for (let j = 0; j < 3; j++) part.idx.push(at, at + 1 + (j + 1) % 3, at + 1 + j, at + 4, at + 1 + j, at + 1 + (j + 1) % 3);
  }
  // A piece's own chance, from one draw of the whole part's. The full build asks for more of it
  // than the lighter one does, and what follows must stand where it stood in the other.
  const apart = (rnd) => mulberry32(Math.floor(rnd() * 4294967296));

  // One triangle: `wid` across at its foot, a point at its end.
  function dart(part, p, t, side, len, wid, c0, c1) {
    const at = part.pos.length / 3, h = _hdMul(side, wid / 2);
    _hdVert(part, _hdAdd(p, h), c0, 9, 0); _hdVert(part, _hdAdd(p, _hdMul(t, len)), c1 || c0, 9, 0); _hdVert(part, _hdSub(p, h), c0, 9, 0);
    part.idx.push(at, at + 1, at + 2);
  }
  // A turned shape whose rings need not be round: at(k, a) is [how far along, how
  // far out, colour] at `k` (0 to 1) of its length and `a` radians round it.
  function turned(part, o, ax, rings, sides, at) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), base = part.pos.length / 3;
    for (let i = 0; i <= rings; i++) for (let j = 0; j < sides; j++) {
      const a = j / sides * 6.2832, [y, r, c] = at(i / rings, a);
      _hdVert(part, _hdAdd(o, _hdAdd(_hdMul(ax, y), _hdAdd(_hdMul(U, Math.cos(a) * r), _hdMul(V, Math.sin(a) * r)))), c, 9, 0);
    }
    for (let i = 0; i < rings; i++) for (let j = 0; j < sides; j++) {
      const a = base + i * sides + j, b = base + i * sides + (j + 1) % sides;
      part.idx.push(a, b, a + sides, b, b + sides, a + sides);
    }
  }
  // A stalk along `pts`: a rod near the eye, one sliver further off.
  function stalk(B, pts, rad, c) {
    if (B.whole()) { handTube(B.pig, pts, rad, 3, c); return; }
    const a = pts[0], b = pts[pts.length - 1], d = _hdSub(b, a), r = typeof rad === 'function' ? rad(0.5) : rad;
    dart(B.pig, b, _hdMul(_hdUnit(d), -1), _hdPerp(_hdUnit(d)), _hdLen(d), r * 3.4, c);
  }
  // Five small teeth round `o`, standing off `ax`: a calyx.
  function teeth(B, o, ax, r, long, lean, c, turn) {
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, turn + k * 1.2566, lean);
      dart(B.pig, _hdAdd(o, _hdMul(f.r, r)), f.t, _hdCross(ax, f.r), long, r * 1.15, c);
    }
  }

  // ── the bell ──────────────────────────────────────────────────────────────
  // `L` long from its foot at `o` along `ax`: one rolled sheet, pink on its outer
  // face and white on its inner, whole for the first half of its length and
  // then five round lobes. Fuller on the side toward the ground.
  function bell(B, o, ax, L, turn, rnd) {
    rnd = apart(rnd);
    const C = colours(), P = B.pig, F = T.bell, U = _hdPerp(ax), V = _hdCross(ax, U), whole = B.whole();
    let low = _hdSub(DOWN, _hdMul(ax, _hdDot(DOWN, ax)));
    low = _hdLen(low) > 0.05 ? _hdUnit(low) : U;
    const step = 1.2566, on = (a, y, r0) => {
      const r = r0 * (1 - (F.ridge || 0) * Math.cos(5 * (a - turn)));          // ribbed down the middle of each lobe
      return _hdAdd(o, _hdAdd(_hdMul(ax, L * y), _hdAdd(_hdAdd(_hdMul(U, Math.cos(a) * r * L), _hdMul(V, Math.sin(a) * r * L)),
                                                        _hdMul(low, L * F.full * Math.sin(Math.PI * Math.min(1, y * 1.05))))));
    };
    if (F.style) {                                           // long enough to stand out of the mouth, with a knob on its end
      const from = _hdAdd(o, _hdMul(ax, L * 0.7)), to = _hdAdd(o, _hdAdd(_hdMul(ax, L * (1 + F.style[0])), _hdMul(DOWN, L * 0.05)));
      stalk(B, [from, to], F.style[1], handLit(C.knob, 0.3));
      if (whole) bead(P, to, _hdUnit(_hdAdd(ax, _hdMul(DOWN, 0.2))), F.style[2] * 1.5, F.style[2], handLit(C.knob, 0.1));
    }
    const base = P.pos.length / 3;
    if (!whole) {                                            // a metre off: a few rings and five lobes
      const m = F.tube[F.tube.length - 1], e = F.lobe[F.lobe.length - 1], [y1, r1] = F.lobe[F.lobe.length - 2], rings = F.far || [[m[0] * 0.8, m[1] * 1.04]], top = base + 5 * rings.length, pink = handLit(handMix(C.out, C.rose, 0.3), 0.55), pale = handLit(C.edge, 0.6), white = handLit(C.within, 0.6);
      for (let k = 0; k < 5; k++) _hdVert(P, on(turn + (k + 0.5) * step, 0, F.tube[0][1]), handLit(C.rose, 0.4), 9, 0, white);
      for (const [y, r] of rings) for (let k = 0; k < 5; k++) _hdVert(P, on(turn + (k + 0.5) * step, y, r), pink, 9, 0, white);
      for (let k = 0; k < 5; k++) _hdVert(P, on(turn + (k + 1) * step, e[0], e[1] * 0.96), pale, 9, 0, white);
      for (let k = 0; F.blunt && k < 5; k++) for (const u of [-1, 1]) _hdVert(P, on(turn + (k + 1 + 0.27 * u) * step, y1, r1), pale, 9, 0, white);
      for (let k = 0; k < 5; k++) {
        const j = (k + 1) % 5, a = top + k, b = top + j, tip = top + 5 + k, l = top + 10 + 2 * k, r = l + 1;
        for (let q = base; q < top; q += 5) P.idx.push(q + k, q + j, q + 5 + k, q + j, q + 5 + j, q + 5 + k);
        if (F.blunt) P.idx.push(a, b, l, b, r, l, l, r, tip); else P.idx.push(a, b, tip);
      }
      if (F.anther) for (let k = 0; k < 2; k++) dart(P, on(turn, e[0] * 0.7, 0), _hdUnit(_hdAdd(ax, _hdMul(k ? U : V, 0.4))), k ? V : U, L * 0.45, L * 0.2, handLit(C.anther, 0.3));   // its heads, out of the mouth
      return;
    }
    // The tube: rings of twenty, each lobe's middle deeper than its edges.
    const M = 4, N = 5 * M, tube = F.tube;
    const outer = (y, u) => {
      const rose = Math.max(0, 1 - y * 2.1), streak = 0.55 * Math.pow(1 - Math.abs(u), 1.5) * (1 - 0.55 * y);
      let c = handMix(C.out, C.rose, Math.min(1, rose * 0.85 + streak));
      if (y < 0.1) c = handMix(C.foot, c, y / 0.1);
      return handLit(handMix(c, C.edge, Math.max(0, Math.abs(u) - 0.45) * 0.7 + Math.max(0, y - 0.78) * 2.2), 0.5);
    };
    const inner = (y) => handLit(handMix(C.throat, C.within, 0.2 + y * 1.4), 0.5);
    tube.forEach(([y, r]) => {
      for (let j = 0; j < N; j++) _hdVert(P, on(turn + j / N * 6.2832, y, r), outer(y, ((j % M) / M) * 2 - 1), 9, 0, inner(y));
    });
    for (let i = 0; i < tube.length - 1; i++) for (let j = 0; j < N; j++) {
      const a = base + i * N + j, b = base + i * N + (j + 1) % N;
      P.idx.push(a, b, a + N, b, b + N, a + N);
    }
    // The lobes, each from its own fifth of the last ring.
    const last = base + (tube.length - 1) * N, y0 = tube[tube.length - 1][0];
    for (let k = 0; k < 5; k++) {
      const s = 0.92 + 0.16 * rnd(), bow = 0.05 * (rnd() - 0.35), slew = 0.1 * (rnd() - 0.5), at = P.pos.length / 3;
      F.lobe.forEach(([y, r], i) => {
        const w = F.wide[i + 1], q = (i + 1) / F.lobe.length;
        for (let j = 0; j <= M; j++) {
          const u = j / M * 2 - 1, a = turn + (k + 0.5 + 0.5 * u * w * tube[tube.length - 1][1] / r + slew * q) * step;
          const yy = y0 + (y - y0) * s - 0.035 * q * u * u;
          _hdVert(P, on(a, yy, r + bow * q + 0.02 * q * Math.abs(u)), outer(yy, u), 9, 0, inner(yy));
        }
      });
      const row = (i, j) => (i < 0 ? last + (k * M + j) % N : at + i * (M + 1) + j);
      for (let i = -1; i < F.lobe.length - 1; i++) for (let j = 0; j < M; j++) {
        P.idx.push(row(i, j), row(i, j + 1), row(i + 1, j), row(i, j + 1), row(i + 1, j + 1), row(i + 1, j));
      }
    }
    // White hair across its mouth, and five amber heads a little way in.
    for (let k = 0; k < F.hair; k++) {
      const a = turn + (k + rnd()) * 6.2832 / F.hair, m = tube[tube.length - 1], p = on(a, m[0] * (0.8 + 0.24 * rnd()), m[1] * 0.72), q = on(a + 2.2 + 1.4 * rnd(), m[0] + 0.22 + 0.14 * rnd(), 0.2 * rnd());
      const d = _hdSub(q, p);
      dart(P, p, _hdUnit(d), _hdPerp(_hdUnit(d)), _hdLen(d), L * 0.05, handLit(C.hairs, 0.8));
    }
    const [long, wide] = F.anther || [0.0013, 0.0003];
    for (let k = 0; k < 5; k++) {
      const at = on(turn + k * step + (F.anther ? 0.5 * (rnd() - 0.5) : 0), F.heads[0], F.heads[1]);
      if (F.anther) { const from = on(turn + k * step, 0.4, 0.2), d = _hdSub(at, from); dart(P, from, _hdUnit(d), _hdPerp(_hdUnit(d)), _hdLen(d), 0.0005, handLit(C.within, 0.6)); }
      bead(P, at, F.anther ? _hdUnit(_hdAdd(ax, [rnd() - 0.5, rnd() - 0.5, rnd() - 0.5])) : ax, long, wide, handLit(C.anther, 0.3));
    }
  }

  // A bud `size` of a whole one: round, its five lobes folded over one another.
  function bud(B, o, ax, size, turn) {
    const C = colours(), len = T.bud[0] * size, rad = T.bud[1] * size, small = Math.max(0, 1 - size * 1.25);
    const c = handMix(handMix(C.shut, C.shut1, 0.3 + 0.4 * Math.sin(turn * 3)), C.tiny, small * 1.3);
    if (!B.whole()) { bead(B.pig, o, ax, len * 1.1, rad * 1.4, handLit(c, 0.3)); return; }        // (six triangles with the outline of a round one)
    const near = size > 0.55, sides = near ? 15 : 5, rings = near ? 6 : 3, twist = turn > 3 ? 1.1 : -1.1;
    turned(B.pig, o, ax, rings, sides, (k, a) => {
      // Its lobes lie over one another round it: five seams, winding a little, sunk and darker.
      const seam = near ? Math.pow(Math.abs(Math.cos((a + twist * k) * 2.5)), 4) : 0;
      return [len * (1 - Math.cos(Math.PI * k)) / 2, rad * Math.pow(Math.sin(Math.PI * (0.06 + 0.93 * k)), 0.62) * (1 - 0.07 * seam),
              handLit(handMix(handMix(c, C.edge, 0.14 * (1 - seam) * k), C.foot, 0.42 * seam + 0.3 * Math.max(0, 0.25 - k)), 0.3)];
    });
  }

  // What a flower sits on: a small green flask with a calyx at its mouth. Back
  // comes where the flower itself starts.
  function flask(B, o, ax, size, c0, c1, turn, crown) {
    const C = colours(), L = T.ovary[0] * size, r = T.ovary[1] * size, end = _hdAdd(o, _hdMul(ax, L));
    if (!B.whole()) { dart(B.pig, end, _hdMul(ax, -1), _hdPerp(ax), L * 1.1, r * 2.2, handLit(c0, 0.3)); return end; }
    handLathe(B.pig, o, ax, [[0, r * 0.5], [L * 0.35, r], [L * 0.75, r * 0.92], [L * 0.98, r * 0.62]], 5, (k) => handLit(handMix(c0, c1, k * 0.8), 0.3));
    teeth(B, _hdSub(end, _hdMul(ax, L * 0.08)), ax, r * 0.72, r * 0.8, 0.5, handLit(crown || C.calyx, 0.4), turn);
    return end;
  }

  // A young fruit: a green egg with its calyx still on it like a crown.
  function young(B, o, ax, size, turn, c) {
    const C = colours(), L = T.young[0] * size, r = T.young[1] * size, end = _hdAdd(o, _hdMul(ax, L));
    if (!B.whole()) { bead(B.pig, o, ax, L, r, handLit(c, 0.3)); dart(B.pig, end, ax, _hdPerp(ax), r * 0.7, r * 1.1, handLit(C.calyx, 0.3)); return; }
    handLathe(B.pig, o, ax, [[0, r * 0.35], [L * 0.18, r * 0.78], [L * 0.45, r], [L * 0.75, r * 0.86], [L * 0.94, r * 0.4]], 7, (k, a) => handLit(handMix(c, C.flush, 0.32 * k * (0.5 + 0.5 * Math.sin(a + turn))), 0.3));
    teeth(B, _hdSub(end, _hdMul(ax, L * 0.08)), ax, r * 0.4, r * 0.62, 0.55, handLit(C.calyx, 0.3), turn);
  }

  // ── the spike ─────────────────────────────────────────────────────────────
  // The line a cluster stands along: from `foot` along `dir`, bowed toward the ground.
  function bowed(B, foot, dir, long, nod, side) {
    const to = _hdUnit(_hdAdd(_hdAdd(_hdMul(dir, 1 - nod), _hdMul(DOWN, nod)), _hdMul(_hdUnit(_hdCross(dir, DOWN)), side)));
    return handPath(foot, dir, to, long, 4, 1);
  }
  // Flowers in a short spike, a letter each, the oldest at its foot: B an open
  // bell, w one withered, b a bud, o a bud no larger than a pinhead, g a young fruit, c the
  // empty calyx of a flower that set none. In pairs, each a quarter turn on.
  function spike(B, foot, dir, what, stem, nod, side, size, rnd) {
    const C = colours(), S = T.spike, n = what.length, long = (stem + S.foot * 0.5 + S.step * n) * size, pts = bowed(B, foot, dir, long, nod, side);
    stalk(B, pts, (k) => 0.00062 - 0.0002 * k, handLit(handMix(C.stalk, C.stalk1, 0.25 + 0.3 * rnd()), 0.2));
    const spin = rnd() * 6.283;
    for (let i = 0; i < n; i++) {
      const a = handAlong(pts, (stem * size + S.foot * 0.5 * size + S.step * size * (i + 0.3)) / long), k = i / Math.max(1, n - 1), turn = rnd() * 6.283;
      const f = handRing(a.dir, spin + Math.floor(i / 2) * 1.5708 + (i % 2) * 3.1416 + 0.5 * (rnd() - 0.5), 1.3 - 0.6 * k);
      const ax = _hdUnit(_hdAdd(f.t, _hdMul(DOWN, S.hang * (0.7 + 0.6 * rnd())))), o = _hdAdd(a.at, _hdMul(f.r, 0.0004)), s = size * (0.9 + 0.2 * rnd()), w = what[i];
      if (w === 'g') { young(B, o, ax, s * (0.72 + 0.4 * rnd()), turn, handMix(C.set0, C.ovary0, rnd())); continue; }
      if (w === 'c') { flask(B, o, ax, s * 0.85, handMix(C.ovary0, C.cupped, 0.6), C.cupped, turn); continue; }
      const end = flask(B, o, ax, s * (w === 'o' ? 0.5 : w === 'b' ? 0.82 : 1), C.ovary0, handMix(C.ovary0, C.flush, 0.5 * rnd()), turn);
      if (w === 'w') {                                       // withered, and not dropped yet: a few brown shreds
        const L = T.bell.long * (0.5 + 0.25 * rnd()), way = _hdUnit(_hdAdd(ax, [rnd() - 0.5, rnd() - 0.5, rnd() - 0.5])), own = apart(rnd);
        if (!B.whole()) { bead(B.pig, end, way, L, L * 0.2, handLit(C.withered, 0.2)); continue; }
        turned(B.pig, end, way, 4, 6, (k, a) => [L * (k + 0.24 * k * (own() - 0.5)), L * (0.09 + 0.1 * Math.sin(3 * k) + 0.16 * k * own() * (1 + Math.cos(a * 3 + turn))), handLit(handMix(C.withered, C.withered1, own()), 0.25)]);
        continue;
      }
      if (w === 'o') bud(B, end, ax, s * (0.32 + 0.16 * rnd()), turn);
      else if (w === 'b') bud(B, end, ax, s * (0.68 + 0.36 * rnd()), turn);
      else bell(B, _hdSub(end, _hdMul(ax, 0.0002)), _hdUnit(_hdAdd(ax, _hdMul(DOWN, 0.25))), T.bell.long * s, turn, rnd);
    }
  }

  // ── the berries ───────────────────────────────────────────────────────────
  // One at `c`, `r` its radius, its foot toward -`ax` and its dark eye at the
  // far end. `flat`: where its neighbours press it, [the way there, how far off];
  // `dents`: where it has shrunk in, [the way there, how deep, how wide].
  // `how`: its eye's colour and the shade where it is pressed, if not its kind's;
  // `folds`: dried, how many run its length; `beak`: the colour of its flower's end, kept.
  function berry(B, c, ax, r, flat, dents, tint, how) {
    const { eye, shade, folds, beak } = how || {};
    const C = colours(), P = B.pig, whole = B.whole(), [n, m] = whole ? [14, 8] : T.far || [6, 4], U = _hdPerp(ax), V = _hdCross(ax, U), base = P.pos.length / 3;
    for (let i = 0; i <= m; i++) {
      const th = Math.PI * i / m, s = Math.sin(th), y = -Math.cos(th);
      for (let j = 0; j < n; j++) {
        const az = (j + (i % 2) * 0.5) / n * 6.2832, d = _hdAdd(_hdMul(ax, y), _hdAdd(_hdMul(U, Math.cos(az) * s), _hdMul(V, Math.sin(az) * s)));
        let k = i === 0 ? 0.72 : 1;                          // drawn in where its stalk was
        for (const q of dents) k -= q[1] * Math.pow(Math.max(0, (_hdDot(d, q[0]) - q[2]) / (1 - q[2])), 1.4);
        const fold = folds ? Math.pow(Math.abs(Math.cos(folds * az / 2 + c[1] * 900)), 3) * s : 0;
        let p = _hdMul(folds ? _hdAdd(d, _hdMul(ax, 0.2 * y)) : d, r * k * (1 - 0.2 * fold));
        let deep = 0.5 * Math.max(0, -y - 0.35);               // little light gets in to the stalk, or between it and its neighbours
        for (const q of flat) {
          const over = _hdDot(p, q[0]) - q[1];
          deep = Math.max(deep, Math.min(1, 1 + over / (0.45 * r)));
          if (over > 0) p = _hdSub(p, _hdMul(q[0], over));
        }
        _hdVert(P, _hdAdd(c, p), handLit(handMix(tint(d, y), shade || C.shade, Math.max(T.deep * deep, 0.6 * fold)), T.clear), 9, 0);
      }
    }
    for (let i = 0; i < m; i++) for (let j = 0; j < n; j++) {
      const a = base + i * n + j, b = base + i * n + (j + 1) % n, e = a + n, f = b + n;
      if (i % 2) { if (i) P.idx.push(a, b, f); if (i < m - 1) P.idx.push(a, f, e); } else { if (i) P.idx.push(a, b, e); if (i < m - 1) P.idx.push(b, f, e); }
    }
    let reach = r;
    for (const q of dents) reach -= r * q[1] * Math.pow(Math.max(0, (_hdDot(ax, q[0]) - q[2]) / (1 - q[2])), 1.4);
    const end = _hdAdd(c, _hdMul(ax, reach)), e = r * T.dot, dark = handLit(eye || C.eye, 0.1), edge = handLit((!eye && C.ring) || handMix(eye || C.eye, tint(ax, 1), 0.35), 0.15);
    if (!whole) { dart(P, _hdAdd(end, _hdMul(ax, r * 0.04)), U, V, e * 2, e * 2.4, beak ? handLit(beak, 0.1) : dark); return; }
    if (beak) {
      const foot = _hdAdd(end, _hdMul(ax, r * 0.1));
      handLathe(P, foot, ax, [[0, r * 0.2], [r * 0.22, r * 0.22], [r * 0.42, r * 0.33]], 5, (k) => handLit(handMix(C.eye, beak, 0.4 + 0.8 * k), 0.2));
      teeth(B, _hdAdd(foot, _hdMul(ax, r * 0.38)), ax, r * 0.27, r * 0.3, 0.5, handLit(beak, 0.2), c[0] * 5000);
      return;
    }
    // What is left of the flower: a small dark ring, sunk a little.
    const at = P.pos.length / 3;
    _hdVert(P, _hdAdd(end, _hdMul(ax, -r * 0.01)), dark, 9, 0);
    for (let j = 0; j < 6; j++) _hdVert(P, _hdAdd(end, _hdAdd(_hdMul(ax, r * 0.05), _hdAdd(_hdMul(U, Math.cos(j * 1.0472) * e), _hdMul(V, Math.sin(j * 1.0472) * e)))), dark, 9, 0);
    for (let j = 0; j < 6; j++) _hdVert(P, _hdAdd(end, _hdAdd(_hdMul(ax, -r * 0.04), _hdAdd(_hdMul(U, Math.cos(j * 1.0472) * e * 1.6), _hdMul(V, Math.sin(j * 1.0472) * e * 1.6)))), edge, 9, 0);
    for (let j = 0; j < 6; j++) { const q = (j + 1) % 6; P.idx.push(at, at + 1 + j, at + 1 + q, at + 1 + j, at + 7 + j, at + 7 + q, at + 1 + j, at + 7 + q, at + 1 + q); }
  }

  // The light on a glossy berry, painted, for the scene has no sky to reflect:
  // three soft points round its upper side, so that one shows from any way.
  function glints(P, c, r) {
    const C = colours(), up = _hdMul(DOWN, -1), A = _hdPerp(up), E = _hdCross(up, A), bright = handLit(C.glint, 0.05), dim = handLit(handMix(C.ripe, C.sky, 0.6), 0.05);
    for (let k = 0; k < 3; k++) {
      const az = 0.5 + k * 2.0944, d = _hdUnit(_hdAdd(_hdMul(up, 0.62), _hdAdd(_hdMul(A, Math.cos(az) * 0.78), _hdMul(E, Math.sin(az) * 0.78)))), S = _hdPerp(d), Q = _hdCross(d, S), at = P.pos.length / 3;
      _hdVert(P, _hdAdd(c, _hdMul(d, r * 1.02)), bright, 9, 0);
      for (let j = 0; j < 6; j++) _hdVert(P, _hdAdd(c, _hdMul(_hdUnit(_hdAdd(d, _hdAdd(_hdMul(S, 0.36 * Math.cos(j * 1.0472)), _hdMul(Q, 0.26 * Math.sin(j * 1.0472))))), r * 1.004)), dim, 9, 0);
      for (let j = 0; j < 6; j++) P.idx.push(at, at + 1 + j, at + 1 + (j + 1) % 6);
    }
  }

  // Berries of `sizes` set round a short bowed stalk and pressed together: each
  // is put down beside the stalk, pushed off its neighbours until they press by
  // no more than `press`, drawn back to the stalk, and flattened where they meet.
  function knot(B, foot, dir, sizes, stem, nod, side, look, rnd) {
    rnd = apart(rnd);
    const C = colours(), n = sizes.length, R = T.berry * look.size, long = stem + (n > 1 ? R * (0.75 + 0.55 * Math.ceil(n / 2)) : 0.0008), pts = bowed(B, foot, dir, long, nod, side);
    stalk(B, pts, (k) => 0.0006 - 0.00012 * k, handLit(look.wood, 0.15));
    const spin = rnd() * 6.283, them = [];
    for (let i = 0; i < n; i++) {
      const r = R * sizes[i] * (0.95 + 0.1 * rnd()), last = i === n - 1 && n % 2, k = last ? 1 : (stem + (long - stem) * (Math.floor(i / 2) + 0.35) / Math.ceil(n / 2)) / long, a = handAlong(pts, k);
      const f = handRing(a.dir, spin + Math.floor(i / 2) * 1.5708 + (i % 2) * 3.1416 + 0.5 * (rnd() - 0.5), last ? 0.25 : 1.35);
      them.push({ r: r, from: a.at, c: _hdAdd(a.at, _hdMul(_hdUnit(_hdAdd(f.t, _hdMul(DOWN, 0.3))), r * 1.02)) });
    }
    for (let turn = 0; turn < 40; turn++) {
      for (let i = 0; i < n; i++) {
        const q = them[i], v = _hdSub(q.c, q.from), d = _hdLen(v) || 1e-9;
        if (d > q.r * 1.02) q.c = _hdSub(q.c, _hdMul(v, 0.35 * (d - q.r * 1.02) / d)); else if (d < q.r * 0.9) q.c = _hdAdd(q.c, _hdMul(v, 0.5 * (q.r * 0.9 - d) / d));
        for (let j = 0; j < i; j++) {
          const w = _hdSub(q.c, them[j].c), e = _hdLen(w) || 1e-9, gap = T.press * (q.r + them[j].r);
          if (e >= gap) continue;
          const push = _hdMul(w, (gap - e) / e * 0.5);
          q.c = _hdAdd(q.c, push); them[j].c = _hdSub(them[j].c, push);
        }
      }
    }
    for (const q of them) {
      const ax = _hdUnit(_hdSub(q.c, q.from)), flat = [], dents = [];
      for (const o of them) {
        const v = _hdSub(o.c, q.c), d = _hdLen(v);
        if (o !== q && d < q.r + o.r) flat.push([_hdMul(v, 1 / d), (d * d + q.r * q.r - o.r * o.r) / (2 * d) - q.r * 0.012]);
      }
      const poor = rnd();
      for (let k = 0; k < look.dents; k++) dents.push([_hdUnit([rnd() - 0.5, rnd() - 0.5, rnd() - 0.5]), look.deep * (0.5 + rnd()), 0.35 + 0.4 * rnd()]);
      const spots = [];
      for (let k = 0; k < look.spots; k++) spots.push([_hdUnit([rnd() - 0.5, rnd() - 0.5, rnd() - 0.5]), 0.5 + 0.45 * rnd(), rnd()]);
      const body = handMix(look.body, look.body1, look.mix * poor);
      berry(B, q.c, ax, q.r, flat, dents, (d, y) => {
        let c = handMix(look.under, body, 0.45 + 0.6 * (y + 1));
        for (const s of spots) { const k = (_hdDot(d, s[0]) - s[1]) / (1 - s[1]); if (k > 0) c = handMix(c, handMix(C.blotch, C.black, s[2] * k), Math.min(1, k * 2.2) * (0.5 + 0.5 * poor)); }
        return c;
      }, look.how);
    }
    // The flowers that set nothing, dry on the stalk among them.
    for (let k = 0; B.whole() && k < look.dry; k++) {
      const a = handAlong(pts, 0.35 + 0.6 * rnd()), f = handRing(a.dir, rnd() * 6.283, 1.1);
      flask(B, a.at, f.t, 0.62 + 0.2 * rnd(), C.flask, C.black, rnd() * 6.283, handMix(C.flask, C.calyx, 0.25));
    }
  }

  // ── a pair in its bracts ──────────────────────────────────────────────────
  // How the bracts of a head stand in each state it goes through: the outer
  // pair and the inner, each [how far off the head's axis they start and how
  // much further they have turned out by their tips (radians), how far their
  // edges are drawn up, length and width (m)]; ruffle; the light through them.
  const DRESS = {
    F: { outer: [0.62, 0.75, 0.9, 0.0145, 0.009], inner: [0.5, -0.1, 1.25, 0.0098, 0.0112], ruffle: 0.1, through: 0.4 },
    L: { outer: [0.72, 0.5, 0.8, 0.0152, 0.0108], inner: [0.6, 0.1, 0.95, 0.0118, 0.0118], ruffle: 0.2, through: 0.4 },
    R: { outer: [1.3, 0.55, 0.6, 0.0152, 0.0112], inner: [1.2, 0.4, 0.75, 0.0122, 0.0112], ruffle: 0.3, through: 0.42 },
    N: { outer: [0.95, 0.9, 0.95, 0.0138, 0.0105], inner: [0.8, 0.8, 1.05, 0.0112, 0.0105], ruffle: 0.42, through: 0.38 },
  };
  DRESS.f = DRESS.F; DRESS.U = DRESS.L; DRESS.r = DRESS.R;
  function bracts(B, o, ax, az, what, size, rnd) {
    const C = colours(), S = DRESS[what], ripe = S === DRESS.R || S === DRESS.N, open = ripe ? 1.1 * (rnd() - 0.4) : 0;
    const young = S === DRESS.F, fade = ripe && rnd() < 0.2 ? 0.5 : 0, green = S === DRESS.L ? 0.75 * rnd() : 0;
    const all = rnd, face = young ? C.leafy : C.red, back = young ? C.leafy1 : C.red1, foot = young ? C.leafy1 : handMix(C.deep1, C.leafy1, green), rim = young ? C.rim : C.rim1;
    for (let k = 0; k < 4; k++) {
      const rnd = apart(all), [lean, curl, cup, long, wide] = k % 2 ? S.inner : S.outer, big = size * (0.9 + 0.22 * rnd()), pale = k === 1 ? fade : 0;
      const f = handRing(ax, az + k * 1.5708 + 0.25 * (rnd() - 0.5), Math.max(0.15, lean + open + (what === 'N' ? 0.75 : 0.36) * (rnd() - 0.5)));
      const shade = (own) => (x, u) => {
        const vein = 0.12 * Math.max(0, Math.cos(9 * (x * 1.3 - Math.abs(u) * 0.7))) + 0.16 * Math.max(0, 1 - 5 * Math.abs(u));
        let c = handMix(handMix(foot, own, Math.min(1, 0.15 + x * 2.6)), rim, 0.75 * Math.pow(Math.max(Math.abs(u) * 0.96, x), 5));
        if (pale) c = handMix(c, C.pale, pale * (0.4 + 0.6 * x));
        return handLit(handMix(c, foot, vein), S.through);
      };
      handSheet(B.pig, _hdAdd(o, _hdSub(_hdMul(f.r, 0.0007), _hdMul(ax, 0.0012 * size))), f.t, f.n, {
        len: long * big, wid: wide * big, rows: B.n(6, 2), cols: B.n(4, 1), profile: handOutline(0.44, k % 2 ? 0.62 : 0.5, k % 2 ? 0.55 : 0.8, 0.9), bend: [0, -curl * (0.8 + 0.4 * rnd())], cup: cup,
        twist: (what === 'N' ? 0.9 : 0.4) * (rnd() - 0.5), wave: B.whole() ? { amp: S.ruffle, k: 1.3 + 0.8 * rnd(), ph: rnd() * 6.283 } : null, col: shade(face), back: shade(back) });
    }
  }
  // The bracts of a head when all is over: rolled and twisted, each its own way,
  // about a shrivelled middle, and the whole of it crumpled; brown (W) or black (D),
  // weathered grey in patches.
  function husk(B, o, ax, az, what, size, rnd) {
    const C = colours(), P = B.pig, from = P.pos.length, hue = what === 'W' ? [C.wine, C.wine1] : [C.black, C.wine1], own = apart(rnd);
    const tone = () => handLit(handMix(handMix(hue[0], hue[1], 0.7 * own()), C.grey, own() < 0.34 ? 0.8 * own() : 0), 0.06);
    handLathe(P, _hdSub(o, _hdMul(ax, 0.0012)), ax, [[0, 0.0007], [0.0016, 0.0021], [0.0036, 0.0019], [0.005, 0.0005]], B.n(7, 3), tone);
    for (let k = 0; k < 4; k++) {
      const big = size * (0.75 + 0.5 * rnd()), f = handRing(ax, az + k * 1.5708 + 0.8 * (rnd() - 0.5), 0.3 + 0.95 * rnd()), turn = 2.6 * (rnd() - 0.5), curl = (rnd() < 0.55 ? 1 : -1) * (0.5 + 1.2 * rnd());
      handSheet(P, _hdAdd(o, _hdMul(f.r, 0.0008)), f.t, f.n, { len: 0.0088 * big, wid: 0.0084 * big, rows: B.n(7, 2), cols: B.n(5, 1), profile: handOutline(0.42, 0.6, 0.7, 0.9), bend: [0.4 * (rnd() - 0.5), curl], cup: (B.whole() ? 1.3 : 0.2) + (B.whole() ? 1.3 : 0.4) * rnd(), twist: (x) => turn * x, col: tone, back: tone });
    }
    // What moves a point is where it is, so that no seam opens.
    const w = 1500, [a, b, c] = [rnd() * 6.283, rnd() * 6.283, rnd() * 6.283], far = 0.0007 * size;
    for (let i = from; i < P.pos.length; i += 3) {
      const [x, y, z] = [P.pos[i] * w, P.pos[i + 1] * w, P.pos[i + 2] * w];
      P.pos[i] += far * (Math.sin(y + a) + 0.6 * Math.sin(1.9 * z + b));
      P.pos[i + 1] += far * (Math.sin(z + b) + 0.6 * Math.sin(1.9 * x + c));
      P.pos[i + 2] += far * (Math.sin(x + c) + 0.6 * Math.sin(1.9 * y + a));
    }
  }
  // One head on its stalk from the axil at `foot`: a pair of tubes in their
  // bracts (F), the same in bud (f), the last tube in red ones (L), two unripe
  // berries in a red cup (U), two ripe before a collar bent back (R), one of
  // them gone (r) or both (N), and the bracts dry, wine-brown (W) or black (D).
  function head(B, foot, dir, what, long, nod, side, size, rnd) {
    const C = colours(), dry = what === 'D' || what === 'W', pts = bowed(B, foot, dir, long * size * (dry ? 0.8 : 1), nod, side);
    const o = pts[pts.length - 1], ax = handAlong(pts, 1).dir, green = what === 'F' || what === 'f';
    stalk(B, pts, (k) => (0.00042 + 0.0004 * k * k * k) * (dry ? 0.75 : 1), handLit(dry ? C.wood1 : green ? C.stalk : handMix(C.stalk1, C.stalk, 'LU'.indexOf(what) >= 0 ? 0.5 * rnd() : 0), 0.15));
    // The two stand side by side, level, and the longer bracts beyond them.
    let X = _hdCross(ax, DOWN);
    X = _hdTurn(_hdLen(X) > 0.25 ? _hdUnit(X) : _hdPerp(ax), ax, 0.9 * (rnd() - 0.5));
    const U = _hdPerp(ax), az = Math.atan2(_hdDot(X, _hdCross(ax, U)), _hdDot(X, U));
    (dry ? husk : bracts)(B, o, ax, az, what, size, rnd);
    for (const s of [1, -1]) {
      const out = _hdUnit(_hdAdd(ax, _hdMul(X, s * 0.2)));
      if (what === 'F' || (what === 'L' && s > 0)) bell(B, _hdAdd(o, _hdAdd(_hdMul(X, s * 0.0016), _hdMul(ax, 0.001))), out, T.bell.long * size * (0.92 + 0.14 * rnd()), rnd() * 6.283, rnd);
      else if (what === 'f') {
        const L = T.bell.long * size * (0.5 + 0.35 * rnd()), r = T.bell.long * size * 0.13, c = handMix(C.shut, C.shut1, rnd());
        handLathe(B.pig, _hdAdd(o, _hdMul(X, s * 0.0016)), out, [[0, r * 0.7], [L * 0.45, r * 0.85], [L * 0.78, r * 1.2], [L * 0.94, r * 0.8], [L, r * 0.1]], B.n(8, 3), (k) => handLit(handMix(c, C.foot, 0.6 * (1 - k)), 0.3));
      } else if (what === 'U' || what === 'R' || (what === 'r' && s > 0)) {
        const unripe = what === 'U', r = T.berry * size * (unripe ? 0.72 : 0.9 + 0.16 * rnd()), c = _hdAdd(o, _hdAdd(_hdMul(ax, r * 0.92 + 0.0008), _hdMul(X, s * r * 0.97))), up = _hdMul(DOWN, -1);
        const body = unripe ? handMix(C.unripe, C.unripe1, rnd()) : C.ripe;
        berry(B, c, _hdUnit(_hdAdd(ax, _hdMul(X, s * 0.35))), r, [], [], (d) => (unripe ? handMix(body, C.edge, 0.25 * Math.max(0, _hdDot(d, up))) : handMix(body, C.sky, 0.55 * Math.pow(Math.max(0, _hdDot(d, up)), 1.6))), unripe ? { eye: C.dull } : null);
        if (!unripe && B.whole()) glints(B.pig, c, r);
      }
    }
  }
  // The leaf a head stands in the axil of, `out` from the shoot: the plant's own
  // colour for the month, brought to what its branches' pictures make of it.
  // Back come points down its blade, [where, the way its face looks, half its width].
  function blade(B, at, out, big, rnd) {
    rnd = apart(rnd);
    const L = T.leaf, lean = 1.1 + 0.25 * rnd(), up = [0, 1, 0], c = [L[2], L[3], L[4]], d = _hdAdd(_hdMul(up, Math.cos(lean)), _hdMul(out, Math.sin(lean))), droop = 0.4 + 0.35 * rnd(), wide = handOutline(0.45, 0.16, 0.92, 0.85);
    const e = handSheet(B.leaf, at, d, _hdSub(_hdMul(up, Math.sin(lean)), _hdMul(out, Math.cos(lean))), { len: 0.006, wid: 0.0016, rows: 1, cols: 1, profile: () => 1, uv: 'par', col: () => _hdMul(c, 0.85) });
    handSheet(B.leaf, e.at, e.dir, e.up, { len: L[0] * big, wid: L[1] * big, rows: B.n(9, 2), cols: B.n(4, 1), profile: wide, bend: [0.12, -droop], cup: 0.28,
      wave: B.whole() ? { amp: 0.05, k: 1.5, ph: rnd() * 6.283 } : null, uv: 'leaf', col: (x) => _hdMul(c, 0.9 + 0.12 * x) });
    const at7 = [];
    for (let i = 0, p = e.at; i < 7; i++) {
      const x = (i + 0.5) / 7, a = 0.12 - (0.12 + droop) * x, way = _hdAdd(_hdMul(e.dir, Math.cos(a)), _hdMul(e.up, Math.sin(a)));
      p = _hdAdd(p, _hdMul(way, L[0] * big / 7));
      at7.push([p, _hdSub(_hdMul(e.up, Math.cos(a)), _hdMul(e.dir, Math.sin(a))), L[1] * big * 0.5 * wide(x)]);
    }
    return at7;
  }
  function buildHeads(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % T.variants, end = o.H * T.back, H = T.heads, seen = {}, stand = [], taken = [];
    // (Out of leaf the plant's own twig is there to be seen, and carries them.)
    if (st !== 'rest') stalk(B, [[0, -0.006, 0], [0, end * 0.5, 0], [0, end, 0]], (k) => T.twig * (1.15 - 0.4 * k), handLit(C.twigs, 0.12));
    for (const [node, side, what] of (st === 'fruit' ? H.set : st === 'late' ? H.past : st === 'rest' ? H.gone : H.bloom)[v]) {
      const key = node + '|' + side, twin = seen[key], a = axil(end, node, side, rnd, v * 0.9 - 0.3 + (twin ? 0.7 : 0)), flat = _hdUnit([a.dir[0], 0, a.dir[2]]);
      seen[key] = true;                                                            // two from one axil stand apart
      stand.push([a, what]);
      if (st !== 'rest' && !twin) taken.push(...blade(B, _hdSub(a.at, [0, 0.0012, 0]), _hdTurn(flat, [0, 1, 0], -0.75), (node ? 1 : 0.8) * (st === 'bud' ? 0.6 : 1) * (0.9 + 0.2 * rnd()), rnd));
    }
    // Each head goes where its stalk can bow to that no leaf or other head is.
    for (const [a, what] of stand) {
      let best = null;
      for (let k = 0; k < 14 && !(best && best[0] > 0.0135); k++) {
        const long = T.stem[0] + (T.stem[1] - T.stem[0]) * rnd(), nod = st === 'flower' || st === 'bud' ? 0.6 + 0.35 * rnd() : 0.25 + 0.75 * rnd(), side = (0.7 + 0.12 * k) * (rnd() - 0.5) * 1.6;
        const pts = bowed(B, a.at, a.dir, long, nod, side), c = _hdAdd(pts[4], _hdMul(handAlong(pts, 1).dir, 0.006));
        let clear = 1;
        for (const [p, n, w] of taken) { const q = _hdSub(c, p), h = n ? _hdDot(q, n) : 0; clear = Math.min(clear, Math.max(Math.abs(h), _hdLen(_hdSub(q, _hdMul(n || q, n ? h : 0))) - w)); }
        if (!best || clear > best[0]) best = [clear, long, nod, side, c];
      }
      taken.push([best[4], null, 0.011]);
      head(B, a.at, a.dir, st === 'bud' ? 'f' : what, best[1], best[2], best[3], st === 'bud' ? 0.6 : 1, rnd);
    }
  }

  // ── through the year ──────────────────────────────────────────────────────
  // Where on the shoot a cluster is: `node` leaves back from its end, on one side.
  function axil(end, node, side, rnd, roll) {
    const az = node * 1.5708 + (side < 0 ? 3.1416 : 0) + 0.5 * (rnd() - 0.5) + (roll || 0), out = [Math.cos(az), 0, Math.sin(az)], lean = (T.lean || 0.85) + 0.25 * (rnd() - 0.5);
    return { at: _hdAdd([0, end - T.gap * node, 0], _hdMul(out, T.twig * 0.6)), dir: [out[0] * Math.sin(lean), Math.cos(lean), out[2] * Math.sin(lean)] };
  }
  function build(B, o) {
    if (T.heads) { buildHeads(B, o); return; }
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % T.variants, S = T.spike, end = o.H * T.back;
    const fruit = st === 'turn' || st === 'fruit' || st === 'held' || st === 'rest', wood = handLit(st === 'held' || st === 'rest' ? C.wood : C.twigs, 0.12);
    stalk(B, [[0, 0, 0], [0, end * 0.5, 0], [0, end, 0]], T.twig, wood);
    const tilt = _hdUnit([0.35 * Math.sin(v * 2.4 + 0.4), 1, 0.3 * Math.cos(v * 1.7)]);
    if (!fruit) {
      const plan = (st === 'late' ? T.past : T.bloom)[v], size = st === 'bud' ? 0.5 : 1, as = (w) => (st === 'bud' ? w.replace(/B/g, 'b').replace(/b/g, 'o') : w);
      spike(B, [0, end, 0], tilt, as(plan[0]), S.stalk * 1.6, T.nod * (0.5 + 0.8 * rnd()), 0.5 * (rnd() - 0.5), size, rnd);
      for (const [node, side, what] of plan[1]) {
        const a = axil(end, node, side, rnd);
        spike(B, a.at, a.dir, as(what), S.stalk * (0.6 + 0.6 * rnd()), 0.35 + 0.3 * rnd(), 0.5 * (rnd() - 0.5), size, rnd);
      }
      return;
    }
    const plan = T.set[v], left = T.left[st] || [1, 1, 0], old = st === 'rest', turn = st === 'turn';
    const look = { size: left[1] * (turn ? 0.76 : 1), wood: turn ? handMix(C.stalk, C.stalk1, 0.5) : st === 'fruit' ? C.stalk1 : C.wood,
                   body: old ? C.old : turn ? handMix(C.ripe, C.unripe, 0.55) : C.ripe, body1: old ? handMix(C.old, C.blotch, 0.4) : turn ? C.unripe : C.under, mix: old ? 0.8 : 0.5,
                   under: turn ? C.unripe : old ? handMix(C.old, C.blotch, 0.25) : C.under, dents: old ? 4 : st === 'held' ? 3 : 0, deep: left[2], spots: old && !T.folds ? 4 : st === 'held' ? 1 : 0, dry: old || st === 'held' ? 3 : 1,
                   how: old && T.folds ? { shade: C.black, folds: T.folds, beak: C.beak } : null };
    const some = (sizes, k) => sizes.filter((_, i) => k > 0 && (i < 1 || (i + 0.5) / sizes.length < left[0] + 0.3 * (rnd() - 0.5)));
    knot(B, [0, end, 0], tilt, some(plan[0], 1), 0.006 + 0.005 * rnd(), 0.62 + 0.45 * ((v * 0.618) % 1), 0.6 * (rnd() - 0.5), look, rnd);
    for (const [node, side, stem, sizes] of plan[1]) {
      const a = axil(end, node, side, rnd), these = some(sizes, left[0] + 0.25 - rnd() * 0.5);
      if (these.length) knot(B, a.at, a.dir, these, stem, 0.45 + 0.35 * rnd(), 0.5 * (rnd() - 0.5), look, rnd);
    }
  }

  // Its year, from the plant's own months (22k-woodyparts.js woodyYear).
  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return '';       // nearly gone, it carries none
    const y = woodyYear(p, month), within = (x) => x !== null && x >= 0 && x <= 1;
    this.bare = y.bare;                                  // the layer asks a part its stage and then, of the same plant, where it sits
    if (within(y.bloom)) return y.bloom < 1 ? 'flower' : 'late';
    if (within(y.fruit)) return 'fruit';
    // Held on the bare twigs: as it was when ripe, and then what winter makes of it.
    if (y.held) return handPhase(month, p.fruit_end % 12 + 1, p.fruit_held_until) < this.fade ? 'held' : 'rest';
    if (y.bloom !== null && y.bloom > 1 && y.fruit !== null && y.fruit < 0) return 'turn';
    if (y.bloom !== null && y.bloom < 0 && y.bloom > -1.5 && !y.bare) return 'bud';
    if (this.dry && (y.bare || y.fruit > 1)) return 'rest';          // its bracts, dry, after the berries
    return '';
  }

  for (const key in KINDS) {
    const K = KINDS[key], part = {
      name: 'axils', len: K.len, wid: K.wid, variants: K.variants, far: 'cross', tile: K.tile, fade: K.fade, dry: !!K.dry, bare: false, stage: stage,
      sit: { share: (s) => of(s)[0], most: (s) => of(s)[1], ends: (s) => of(s)[2], how: 'along', back: K.back },
      build: (B, o) => { T = K; build(B, o); },
    }, of = (s) => (part.bare && K.bare[s]) || K.carry[s] || [0, 0, 0];
    WOODY_MODELS[key] = { key: key, makes: { flowers: true, fruit: true }, spread: K.spread, parts: [part] };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, KINDS: KINDS };
})();

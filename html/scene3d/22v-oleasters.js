// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Small flowers and stalkless fruit along a silver twig, made by hand:
//    the oleasters (V4.68, F369) ────────────────────────────────────────────
//
// A shrub here is the body the app grows for it (03d-woody.js). This is the one
// part its model sets on that body's shoots (22k-woodyparts.js), through its
// year: **a length of twig with what sits in the axils along it**. Built on
// 15j-byhand.js's pen from photographs (iNaturalist photo ids).
//
// **The Silverberry**, *Elaeagnus commutata*. The owner chose two photographs of
// its fruit and two of its winter, and asked for a shrub with more branches (its
// form is 22h-habit.js's, V4.67).
//   * in June (397099785, 511773331): the year's shoots are laden. At one node of
//     397099785 five flowers are open and some ten more in bud, and on 10 cm of shoot
//     in 511773331 thirteen or fourteen open ones face the camera. Each is a scaly
//     silver tube of 6 mm on a short stalk, and four pointed lobes of 4 to 5 mm folded
//     down the middle, yellow inside and silver outside; the buds are silver clubs of
//     7 to 9 mm. They hang in a ring under the leaves, that stand singly or in
//     rosettes on short side shoots, broad, waved along their edges, silver-green with
//     a pale midrib;
//   * in August (209892866): eight berries in two close rows on 6 cm of a rusty
//     twig, 10 by 11 mm, mealy silver with a flush of mauve, a small scar at the tip.
//     By then the leaves have gone from June's silver to sage (and in 286774448,
//     7857934);
//   * bare (117211969, 26884015, 345424582): packs of three to fifteen under the
//     new twigs, or singles at the nodes, 10 by 11 to 13 mm, silver, granular with
//     dark and rusty scales (7857934), a little furrowed by the end of winter. Many
//     keep their flower's dried tube, 5 to 6 mm, with four small lobes at its end.
//     One in a few has gone dark. A dry leaf or two stays.
//   (Its young fruit in July is an estimate: no photograph here is of that month.)
//
// **The Canada Buffaloberry**, *Shepherdia canadensis*, male and female on separate
// plants (the owner, of the willows: *"get both sexes made and mix them"*).
//   * April (200644826): a bare twig with a fat bronze bud at its end and in pairs
//     below, two leaves pressed face to face in scurf, 7 to 9 mm on a stalk of 4 to
//     5; at the nodes under them the first flowers, 4 mm across: four yellow-green
//     lobes laid open, eight stamens standing out of each. The catalogue records
//     May, and in May (282977572) they are at every node, in tight clumps of some
//     6 mm under the feet of the young leaves, most of them gone over: pale gold cups
//     with cream anthers standing out of them. A leaf is an oval of 3 to 4 cm, each half
//     of it swelling, the midrib in a groove, dark green under a frost of white scales
//     half a millimetre across. Both plants are males;
//   * July (250498382, 296388329): one to eleven berries round a node, under its
//     pair of leaves, on stalks of 3 to 5 mm: ovals of 6 by 7 mm, clear bright red,
//     each with some forty pale scales and a small dark scar at its tip. A leaf is
//     broader by then, deep green above, silver and dotted with rust beneath
//     (115112382, 230162250), and the shoot's end is a rusty bud (115112382);
//   * bare (590280377, 354191546): the leaf buds as in April, and at the nodes under
//     them next year's flowers, five to eight scurfy beads knobbed on a stub of their
//     own, rust on one plant and grey-brown on the other; a few dead leaves curled on
//     the twig, tan on one and dark red-brown on the other.
//   **No photograph here shows a female in flower**, so none lets the two be told
//   apart by it. Hers is the key's: the same four lobes, less open, with a style and
//   no stamens. In fruit there is no doubt.
//
// **The Silver Buffaloberry**, *Shepherdia argentea* (V5.19), male and female too. All it
// carries stands on short dark spurs, 1 to 3 cm long, in pairs at right angles off a straight
// silver twig, a pair every 3 or 4 cm; one in a few is a bare thorn.
//   * May (499890722, 370153286, 72375592): on each spur a ball of flowers 8 to 15 mm across,
//     gold, four lobes with rusty tips and rust behind, a male's eight stamens standing out;
//     among them some still shut, and at the spur's end one or two silver leaves just out;
//   * summer (9801114, 99666902, 460335902): blunt straps of 3 to 5 cm by one, silver on both
//     faces, in tufts at the spurs' ends; from August her berries, round, clear red, 6 to 7 mm,
//     five to a dozen in a bunch about a joint;
//   * bare (102797041, 592011248): hers are still there in late autumn, each with a dark star
//     where its flower was, by a few pale leaves dried into rolls; on the spurs of both next
//     year's flowers, pale round beads of 2 to 3 mm crowded on the last of each.
//   As with its kin, a female in flower is the key's and not a photograph's.
//
// Estimates, stated (P9): what share of a plant's shoots flower and fruit
// (`carry`, `bare`), and how many a branch's picture shows; how the flowers are
// dealt to one twig (`bloom`, `nodes`) and the berries (`set`); a female buffaloberry's
// flower; both plants' June and July fruit. A model is the plant's form and
// nothing of its uses or its meaning to any people (P12).
(function () {
  // What is so of each of its kin.
  // len, wid: the box one part is built in (m); leafy: how far back from its twig's
  // end its foot is in leaf, in its own lengths, always or by stage; stick: how much of it is the year's
  // own shoot, that stands out beyond the plant's last leaves; out of leaf a silverberry's
  // lies along its whole length, so that its fruit is under the bare new twig as it is
  // on the plant. twig: how thick (m).
  // leaf: a leaf of its own, [length, width (m), and its red, green and blue by the
  // plant's own for the month]; grown: those three again for the stages it is full
  // grown in, and how much broader it is by then; pairs: they stand opposite; oval: its
  // outline (`handOutline`'s four); fine: into how many rows and columns it is cut; swell: how far each half stands up of its midrib and
  // how far its edge turns under, by the half's width; waves: how far its edge does;
  // mottle: how uneven its colour; foot: its stalk (m); pale: the colour of its under
  // face, by the same; frost, scales: that of the scales on its upper one, and how many,
  // by stage; plain: that of the whole leaf in the lighter build, which has none to pale it.
  // flower, bud, star, nib: how a flower and a bud are made (m, and radians); knob: a
  // flower's winter bead, [length, radius], and how long seven of them stand.
  // berry: [radius, half its length]; press: how close two may lie, by their radii; stem:
  // a stalk, least and most; tail: the share that keep their flower's tube; ripple, rough:
  // how furrowed and how puckered, ripe and held; specks, speck: how many scales on it, and
  // how large; gloss: it shines.
  // carry: in leaf, by stage: [the share of its shoot ends that have a part, the most
  // of them, the share of the shoots in a branch's picture that do]; bare: out of leaf.
  const KINDS = {
    'elaeagnus commutata': {
      len: 0.13, wid: 0.11, spread: 1, variants: 6, tile: 256, leafy: 0.3, stick: 0.73,
      twig: 0.0013, leaf: [0.047, 0.0215, 1.05, 1.06, 1.13], grown: { green: [0.95, 1.04, 1], fruit: [0.92, 1.03, 0.98] }, oval: [0.52, 0.12, 0.7, 0.8], swell: [0.2, 0.06], waves: 0.2, mottle: 0.17,
      flower: { stalk: 0.0022, nod: 0.3, tube: [[0, 0.0006], [0.0012, 0.00105], [0.0024, 0.00085], [0.0032, 0.0008], [0.0052, 0.0013], [0.0062, 0.0016]],
                lobe: [0.0046, 0.0038, 1.3, 0.55], heads: 0.00042 },
      bud: [[0, 0.0005], [0.0012, 0.00095], [0.0026, 0.00072], [0.0048, 0.00085], [0.0064, 0.0016], [0.0076, 0.0013], [0.0086, 0.0002]],
      // By variant, what stands along its twig: [how far from the part's foot, how many
      // leaves, what flowers with them]: F open, b in bud, o a small bud.
      bloom: [[[0.012, 4, 'FbFbFbFFbo'], [0.036, 5, 'FbFFbFbFFbo'], [0.061, 5, 'FbFbFFbFbbo'], [0.085, 4, 'FbbFboboo']],
              [[0.004, 1, 'FbFbF'], [0.013, 1, 'FbFFb'], [0.023, 1, 'FFbbo'], [0.032, 1, 'FbFbF'], [0.042, 1, 'FbFFb'], [0.051, 1, 'FbFbo'], [0.061, 1, 'FbFFb'], [0.07, 1, 'FbFbo'], [0.079, 1, 'Fbboo'], [0.09, 3, 'Fbbooo']],
              [[0.008, 3, 'FbFbFFbo'], [0.03, 5, 'FbFFbFbFFbo'], [0.056, 5, 'FbFbFFbFbo'], [0.083, 5, 'FbbFboFboo']],
              [[0.006, 1, 'FbFbF'], [0.016, 2, 'FbFFbo'], [0.026, 1, 'FbFb'], [0.036, 1, 'FbFbF'], [0.047, 2, 'FbFFbo'], [0.057, 1, 'FbFbo'], [0.067, 1, 'FbFb'], [0.077, 1, 'Fbbbo'], [0.089, 3, 'FbbFboo']],
              [[0.016, 5, 'FbFFbFbFFbo'], [0.044, 4, 'FbFbFFbFbo'], [0.069, 4, 'FbFFbFbbo'], [0.09, 3, 'FbbFboo']],
              [[0.004, 2, 'FbFFbo'], [0.015, 1, 'FbFbF'], [0.026, 1, 'FbFbo'], [0.037, 2, 'FbFbFFb'], [0.05, 1, 'FbFbo'], [0.062, 2, 'FbFbFFbo'], [0.075, 1, 'FbFbo'], [0.088, 3, 'Fbbbooo']]],
      // By variant, its berries in groups: [how far from the part's foot, how long a run, how many, how much they hang].
      set: [[[0.022, 0.034, 8, 0.4]], [[0.024, 0.012, 4, 0.7], [0.064, 0, 2, 0.8]], [[0.02, 0.03, 14, 0.4]],
            [[0.03, 0, 2, 0.8], [0.062, 0.004, 2, 0.8]], [[0.03, 0.018, 7, 0.5]], [[0.04, 0.014, 5, 1.3]]],
      berry: [0.0048, 0.0056], press: 0.85, stem: [0.0012, 0.0034], tail: 0.5, ripple: [0.012, 0.03], rough: [0.012, 0.04], specks: 52, speck: 0.00021, clear: 0.08,
      carry: { bud: [0.8, 800, 1], flower: [0.95, 900, 1], green: [0.5, 700, 0.5], fruit: [0.5, 800, 0.5] }, bare: { held: [0.95, 570, 0.3] },
      twigs: '#a08870', wood: '#7a5d4f', stalk: '#b4a98c',
      silver: '#c6c9b8', silver1: '#9fa590', scurf: '#a98e66',
      lobe: '#e6ca22', lobe1: '#c2a01a', throat: '#8f7a1c', head: '#ece2b4', shut: '#c9ccb8', shut1: '#b3b28f',
      ripe: '#a3a697', under: '#75786b', shade: '#4a4b45', bright: '#c6c8ba', flush: '#9f8f88', fleck: '#7b7760', fleck1: '#a4875c', scale: '#dcdccf', eye: '#7a604a', husk: '#b9ad90', husk1: '#7c6246', unripe: '#a9b796', dead: '#5b554c', litter: '#c4b796', litter1: '#97835f',
    },
    'shepherdia canadensis': {
      len: 0.082, wid: 0.1, spread: 1, variants: 6, tile: 192, leafy: { rest: 0.73, bud: 0.73, flower: 0.73, green: 0.6, fruit: 0.5 }, stick: 0.73, sexes: ['female', 'male'], pairs: true,
      twig: 0.0012, leaf: [0.034, 0.0155, 0.32, 0.46, 0.42], grown: { green: [0.42, 0.56, 0.47, 1.12], fruit: [0.42, 0.56, 0.45, 1.2] }, plain: [0.66, 0.79, 0.78], oval: [0.46, 0.14, 0.64, 0.55], swell: [0.3, 0.16], foot: 0.0042, pale: [1.35, 1.2, 1.6], frost: [1.9, 1.6, 3.6], scales: { flower: 170, green: 90, fruit: 40 },
      star: { stalk: 0.0011, cup: 0.0009, lobe: [0.0021, 0.0019, 1.25], heads: 0.0014 },
      nib: [[0, 0.0005], [0.0042, 0.00055], [0.0054, 0.0011], [0.0076, 0.00165], [0.0096, 0.00178], [0.0114, 0.0012], [0.0126, 0.0002]],
      knob: [0.0019, 0.0009, 0.0052],
      // By variant, the nodes of its twig: [how far from the part's foot, leaves, how many flowers a side].
      nodes: [[[0.008, 2, 6], [0.03, 2, 7], [0.054, 4, 5]], [[0.014, 2, 7], [0.038, 2, 5], [0.056, 4, 4]], [[0.005, 2, 5], [0.022, 2, 6], [0.04, 2, 4], [0.056, 3, 3]],
              [[0.016, 2, 5], [0.036, 2, 7], [0.056, 3, 4]], [[0.01, 2, 7], [0.032, 2, 4], [0.055, 4, 5]], [[0.02, 2, 6], [0.041, 2, 6], [0.057, 3, 3]]],
      set: [[[0.024, 0.018, 11, 0.5]], [[0.02, 0.004, 4, 0.7], [0.046, 0.002, 3, 0.7]], [[0.032, 0.01, 7, 0.6]],
            [[0.046, 0.001, 2, 0.8], [0.018, 0.005, 5, 0.6]], [[0.02, 0.013, 9, 0.5], [0.049, 0, 1, 0.7]], [[0.036, 0.007, 6, 0.6]]],
      berry: [0.0031, 0.0035], press: 0.92, stem: [0.0014, 0.0036], tail: 0, ripple: [0, 0], rough: [0, 0], specks: 44, speck: 0.0002, clear: 0.3, gloss: true,
      carry: { flower: [0.9, 850, 0.85], green: [0.55, 650, 0.45], fruit: [0.55, 700, 0.45] }, bare: { rest: [0.9, 540, 0.38], bud: [0.9, 540, 0.7] },
      twigs: '#a5653a', wood: '#8d7a66', stalk: '#b0642f',
      silver: '#a9b53c', silver1: '#c2c45a', scurf: '#9a7a3e', outer: '#a99448', lobe: '#b9bf48', lobe1: '#8f9a34', throat: '#6f7a2c', head: '#ece6a8', thread: '#d9dca0', style: '#c9a24a',
      spent: '#ebc483', spent1: '#c08f4e',
      bud: '#94582f', bud1: '#5e3319', bud2: '#b98a56', bead: '#96502c', bead1: '#6e351b',
      ripe: '#c4120e', under: '#8e0c0c', shade: '#5a0808', bright: '#e2341e', flush: '#d8401c', fleck: '#eaa87c', fleck1: '#e8b48c', scale: '#f2c8a4', eye: '#5a2a1c', husk: '#8a5a34', husk1: '#5a3a24',
      glint: '#fbeae2', unripe: '#8fae4a', unripe1: '#c2b84c', dead: '#8a1210', litter: '#d8b080', litter1: '#a8763f', rust: '#5a2a20', rust1: '#3a1814',
    },
    // `spurs`, by variant, the pairs along its twig: [how far from the part's foot, then of the one and of the other how long it
    // is and how many flowers stand on it, or 0 for a thorn]. round: how many sides and rings a berry has, near and far.
    'shepherdia argentea': {
      len: 0.13, wid: 0.105, spread: 1, variants: 6, tile: 192, leafy: { rest: 0.77, bud: 0.77, held: 0.77, flower: 0.77, green: 0.6, fruit: 0.5 }, stick: 0.77, sexes: ['female', 'male'], pairs: true,
      twig: 0.0013, leaf: [0.039, 0.0108, 0.98, 1, 1.02], plain: [0.92, 0.95, 0.97], oval: [0.56, 0.16, 0.5, 0.7], swell: [0.12, 0.05], foot: 0.003, pale: [1.12, 1.1, 1.14], frost: [1.35, 1.32, 1.4], scales: { flower: 24, green: 36, fruit: 36 }, fine: [7, 2],
      star: { stalk: 0.0011, cup: 0.0009, lobe: [0.0024, 0.0017, 1.2], heads: 0.0016, four: true },
      nib: [[0, 0.0004], [0.002, 0.0006], [0.005, 0.0012], [0.0085, 0.0011], [0.0112, 0.0002]],
      knob: [0.0024, 0.0012, 0.008],
      spurs: [[[0.02, 0.014, 9, 0.019, 8], [0.053, 0.012, 8, 0.026, 0], [0.084, 0.011, 8, 0.009, 7]], [[0.012, 0.018, 8, 0.012, 9], [0.045, 0.016, 9, 0.013, 8], [0.079, 0.022, 0, 0.01, 8]],
              [[0.028, 0.028, 0, 0.014, 10], [0.066, 0.012, 9, 0.016, 8]], [[0.01, 0.01, 7, 0.02, 9], [0.038, 0.013, 8, 0.024, 0], [0.062, 0.017, 9, 0.011, 8], [0.088, 0.008, 6, 0.009, 6]],
              [[0.022, 0.015, 9, 0.013, 8], [0.058, 0.021, 10, 0.027, 0]], [[0.016, 0.02, 9, 0.024, 0], [0.05, 0.011, 8, 0.014, 9], [0.082, 0.013, 8, 0.02, 0]]],
      set: [[[0.02, 0.006, 8, 0.6], [0.053, 0.004, 5, 0.6]], [[0.045, 0.008, 10, 0.6], [0.012, 0.002, 3, 0.7]], [[0.028, 0.005, 7, 0.6], [0.066, 0.004, 6, 0.6]],
            [[0.038, 0.004, 6, 0.6], [0.062, 0.006, 8, 0.6]], [[0.022, 0.008, 11, 0.6], [0.058, 0.002, 3, 0.7]], [[0.016, 0.004, 5, 0.6], [0.05, 0.006, 9, 0.6]]],
      berry: [0.0033, 0.0034], round: [10, 6, 4, 3], press: 0.95, stem: [0.0016, 0.0046], tail: 0, ripple: [0, 0], rough: [0, 0], specks: 16, speck: 0.00022, clear: 0.25, gloss: true, shed: 0.0092,
      carry: { flower: [0.95, 1000, 0.42], green: [0.55, 650, 0.45], fruit: [0.7, 800, 0.55] }, bare: { rest: [0.9, 380, 0.14], bud: [0.9, 460, 0.3], held: [0.6, 330, 0.17] },
      twigs: '#b6b2ad', wood: '#959089', stalk: '#a89a78', spur: '#847c75', spur1: '#625b55', thorn: '#998f85',
      silver: '#f0cb86', silver1: '#dcae69', scurf: '#a07650', outer: '#d3a567', crumb: '#f0c88f', lobe: '#f6da88', lobe1: '#e0ae62', throat: '#b8914a', head: '#f9e39a', thread: '#ead07a', style: '#d9b04a',
      spent: '#c99a55', spent1: '#8e6234',
      bud: '#c6c2ae', bud1: '#948d76', bud2: '#e3dbc6', bead: '#cbbca2', bead1: '#93816a',
      ripe: '#c41f17', under: '#8c140f', shade: '#560e0a', bright: '#e8503c', flush: '#d4301d', fleck: '#f0b58a', fleck1: '#e8a878', scale: '#f8dcbc', eye: '#43231a', husk: '#8a5a34', husk1: '#5a3a24',
      glint: '#fff0e6', unripe: '#9aa86a', unripe1: '#c4bd84', dead: '#8f1c12', litter: '#dccba6', litter1: '#ad9168', rust: '#a78a62', rust1: '#7a6044',
    },
  };
  let T = KINDS['elaeagnus commutata'];       // the kind being built
  let strewn = 0, hue = [1, 1, 1];             // and how many scales its leaves have this stage, and their colour by the plant's

  function colours() {
    if (!T.C) {
      T.C = {};
      for (const name in T) if (typeof T[name] === 'string' && T[name][0] === '#') T.C[name] = handRgb(T[name]);
    }
    return T.C;
  }

  // The way the ground lies from a shoot in leaf, that leans as most do, and from a bare twig, which is steeper.
  const LOW = [0, -0.5, -0.866], STEEP = [0, -0.85, -0.527];

  // Round a shoot, a little more to the sky's side of it than to the ground's; on a branch's picture `more`, that side being the one it is seen from.
  const sunny = (az, more) => az + (more || 0.5) * Math.cos(az);

  // ── small shapes ──────────────────────────────────────────────────────────
  // A bead of six triangles: a small bud, an anther.
  function bead(part, o, ax, len, rad, c0, c1) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), at = part.pos.length / 3, mid = _hdAdd(o, _hdMul(ax, len * 0.55));
    _hdVert(part, o, c0, 9, 0);
    for (let j = 0; j < 3; j++) _hdVert(part, _hdAdd(mid, _hdAdd(_hdMul(U, rad * Math.cos(j * 2.0944)), _hdMul(V, rad * Math.sin(j * 2.0944)))), c1 || c0, 9, 0);
    _hdVert(part, _hdAdd(o, _hdMul(ax, len)), c1 || c0, 9, 0);
    for (let j = 0; j < 3; j++) part.idx.push(at, at + 1 + (j + 1) % 3, at + 1 + j, at + 4, at + 1 + j, at + 1 + (j + 1) % 3);
  }
  // A piece's own chance, from one draw of the whole part's. The full build asks for more of it
  // than the lighter one does, and what follows must stand where it stood in the other.
  const apart = (rnd) => mulberry32(Math.floor(rnd() * 4294967296));

  // One triangle, `wid` across at its foot `p` and a point `len` along `t`, its face to `n`.
  function dart(part, p, t, n, len, wid, c0, c1, bk) {
    const at = part.pos.length / 3, h = _hdMul(_hdUnit(_hdCross(t, n)), wid / 2);
    _hdVert(part, _hdAdd(p, h), c0, 9, 0, bk); _hdVert(part, _hdAdd(p, _hdMul(t, len)), c1 || c0, 9, 0, bk); _hdVert(part, _hdSub(p, h), c0, 9, 0, bk);
    part.idx.push(at, at + 1, at + 2);
  }
  // A stalk along `pts`: a rod near the eye, one sliver further off.
  function stalk(B, pts, rad, c, sides) {
    if (B.whole()) { handTube(B.pig, pts, rad, sides || 3, c); return; }
    const a = pts[0], b = pts[pts.length - 1], d = _hdUnit(_hdSub(b, a)), r = typeof rad === 'function' ? rad(0.5) : rad;
    dart(B.pig, b, _hdMul(d, -1), [d[2], d[0], d[1]], _hdLen(_hdSub(b, a)), r * 3.2, typeof c === 'function' ? c(0.5) : c);
  }

  // ── the flowers ───────────────────────────────────────────────────────────
  // One, its foot at `o`: a scaly silver tube, and from its mouth four pointed
  // lobes folded down the middle, yellow on their inner face.
  function funnel(B, o, dir, size, turn, down, rnd) {
    rnd = apart(rnd);
    const C = colours(), F = T.flower, P = B.pig, tube = F.tube, end = tube[tube.length - 1], [long, wide, lean, fold] = F.lobe;
    const foot = _hdAdd(o, _hdMul(dir, F.stalk * size * (0.6 + 0.8 * rnd()))), ax = _hdUnit(_hdAdd(dir, _hdMul(down, F.nod * (0.4 + rnd()))));
    const mouth = _hdAdd(foot, _hdMul(ax, end[0] * size)), silver = handLit(C.silver, 0.2), rust = handLit(handMix(C.silver1, C.scurf, 0.4), 0.2);
    if (!B.whole()) {
      dart(P, mouth, _hdMul(ax, -1), _hdPerp(ax), _hdLen(_hdSub(mouth, o)), end[1] * 2.1 * size, silver);
      for (let k = 0; k < 4; k++) { const f = handRing(ax, turn + k * 1.5708, lean); dart(P, mouth, f.t, f.n, long * size * 1.05, wide * size * 1.4, handLit(C.lobe, 0.4), handLit(C.lobe, 0.4), C.silver); }   // (as much yellow as a real lobe)
      return;
    }
    stalk(B, [o, foot], 0.0004 * size, silver);
    handLathe(P, foot, ax, tube.map(([y, r]) => [y * size, r * size]), 5, (k, a) => handLit(handMix(silver, rust, 0.5 + 0.5 * Math.sin(a * 3 + k * 9 + turn)), 0.2));
    // Its throat, a shallow cone a little in from the mouth.
    const at = P.pos.length / 3;
    _hdVert(P, _hdSub(mouth, _hdMul(ax, 0.0012 * size)), handLit(C.throat, 0.2), 9, 0);
    for (let j = 0; j < 6; j++) _hdVert(P, _hdAdd(mouth, _hdMul(handRing(ax, j * 1.0472, 0).r, end[1] * size * 0.98)), handLit(C.lobe1, 0.35), 9, 0);
    for (let j = 0; j < 6; j++) P.idx.push(at, at + 1 + j, at + 1 + (j + 1) % 6);
    for (let k = 0; k < 4; k++) {
      const f = handRing(ax, turn + k * 1.5708 + 0.12 * (rnd() - 0.5), lean + 0.35 * (rnd() - 0.5)), s = 0.92 + 0.16 * rnd();
      handSheet(P, _hdAdd(mouth, _hdMul(f.r, end[1] * size * 0.55)), f.t, f.n, {
        len: long * size * s, wid: wide * size, rows: 3, cols: 2, profile: handOutline(0.36, 0.72, 1.15, 0.8), bend: [0.35, -0.35 - 0.3 * rnd()], cup: fold,
        col: (x, u) => handLit(handMix(handMix(C.lobe1, C.lobe, 0.25 + x * 1.6), C.lobe1, u === 0 ? 0.4 : 0), 0.45), back: (x, u) => handMix(C.silver, C.scurf, 0.3 * Math.abs(u)) });
      const g = handRing(ax, turn + (k + 0.5) * 1.5708, 0.3);
      bead(P, _hdAdd(mouth, _hdMul(g.r, end[1] * size * 0.5)), g.t, F.heads * 3.4 * size, F.heads * size, handLit(C.head, 0.3));
    }
  }
  // A bud `size` of a whole one: a silver club, four-sided where its lobes are folded.
  function club(B, o, dir, size, turn) {
    const C = colours(), c = handLit(handMix(C.shut, C.shut1, 0.5 + 0.5 * Math.sin(turn * 5)), 0.2), prof = T.bud, L = prof[prof.length - 1][0] * size;
    if (!B.whole()) { bead(B.pig, o, dir, L, prof[4][1] * size, c); return; }
    handLathe(B.pig, o, dir, prof.map(([y, r]) => [y * size, r * size]), 4, (k) => handLit(handMix(c, k > 0.62 ? C.lobe1 : C.scurf, k > 0.62 ? 0.18 : 0.12), 0.2));
  }

  // A buffaloberry's: four small lobes laid open on a cup. A male's has eight
  // stamens standing out of it; a female's a style and none.
  function star(B, o, dir, size, male, turn, rnd, spent) {
    rnd = apart(rnd);
    const C = colours(), S = T.star, P = B.pig, [long, wide, lean] = S.lobe, foot = _hdAdd(o, _hdMul(dir, S.stalk * size * (0.5 + rnd()))), mouth = _hdAdd(foot, _hdMul(dir, S.cup * size)), open = lean * (spent ? 0.42 + 0.3 * rnd() : male ? 1.1 : 0.72);
    const c = spent ? handMix(C.spent, C.spent1, 0.6 * rnd()) : handMix(C.lobe, C.silver1, rnd()), c1 = spent ? C.spent1 : C.lobe1;
    if (!B.whole()) {
      for (let k = 0; k < 2; k++) { const f = handRing(dir, turn + k * 1.5708, 1.5); dart(P, _hdSub(mouth, _hdMul(f.t, long * size)), f.t, dir, long * size * 2, wide * size * 1.5, handLit(c, 0.35)); }
      return;
    }
    if (!S.four) { stalk(B, [o, foot], 0.0003 * size, handLit(c1, 0.2)); bead(P, foot, dir, S.cup * 1.4 * size, 0.0008 * size, handLit(C.scurf, 0.2), handLit(C.throat, 0.2)); }
    for (let k = 0; k < 4; k++) {
      const f = handRing(dir, turn + k * 1.5708, open + 0.3 * (rnd() - 0.5));
      handSheet(P, mouth, f.t, f.n, { len: long * size, wid: wide * size, rows: spent ? 2 : 3, cols: 2, profile: handOutline(0.4, 0.7, 0.8, 0.9), bend: spent ? [0.2, 0.9 * rnd() - 0.2] : [0.1, -0.5 * rnd()], cup: spent ? 0.6 : 0.35, col: (x, u) => handLit(handMix(c1, c, 0.3 + x), 0.4), back: () => (spent ? c : C.outer) });
    }
    if (male) for (let k = 0, n = spent ? 4 : S.four ? 5 : 8; k < n; k++) {
      const f = handRing(dir, turn + (k + 0.5) * 6.2832 / n, 0.4 + 0.4 * rnd()), L = S.heads * size * (0.8 + 0.5 * rnd());
      dart(P, mouth, f.t, f.n, L * 1.2, 0.0003 * size, handLit(C.thread, 0.4));
      if (S.four) for (const n of [f.n, _hdCross(f.t, f.n)]) dart(P, _hdAdd(mouth, _hdMul(f.t, L * 1.5)), _hdMul(f.t, -1), n, L * 0.6, 0.0008 * size, handLit(C.head, 0.4));
      else bead(P, _hdAdd(mouth, _hdMul(f.t, L)), f.t, 0.0007 * size, 0.00036 * size, handLit(C.head, 0.4));
    } else handTube(P, [mouth, _hdAdd(mouth, _hdMul(dir, 0.0017 * size))], 0.00013 * size, 3, handLit(C.style, 0.3));
  }
  // The naked bud a buffaloberry winters in: two young leaves pressed face to face
  // in rusty scurf, so broader than it is deep, on a stalk of its own.
  function nib(B, o, dir, size, turn, rnd) {
    rnd = apart(rnd);
    const C = colours(), P = B.pig, prof = T.nib, last = prof.length - 1, L = prof[last][0] * size, c = handMix(C.bud, C.bud2, 0.8 * rnd());
    if (!B.whole()) { dart(P, o, dir, _hdPerp(dir), L * 0.45, 0.0012 * size, handLit(C.bud1, 0.1)); bead(P, _hdAdd(o, _hdMul(dir, L * 0.36)), dir, L * 0.64, 0.0016 * size, handLit(c, 0.1)); return; }
    const A = _hdPerp(dir), U = _hdTurn(A, dir, turn), V = _hdCross(dir, U), n = 10, at = P.pos.length / 3, skin = (y, r, a, k) => _hdAdd(_hdAdd(o, _hdMul(dir, y * size)), _hdAdd(_hdMul(U, Math.cos(a) * r * size * k), _hdMul(V, Math.sin(a) * r * size * k * (y > prof[1][0] ? 0.68 : 1))));
    prof.forEach(([y, r], i) => {
      for (let j = 0; j < n; j++) {                            // a dark seam down each edge, where the two meet, and a rib down each face
        const a = j / n * 6.2832, seam = Math.pow(Math.abs(Math.cos(a)), 8), rib = Math.pow(Math.abs(Math.sin(a)), 14), grain = rnd();
        _hdVert(P, skin(y, r, a, 1 + 0.1 * (grain - 0.5)), handLit(handMix(handMix(handMix(C.bud1, c, 0.35 + 0.8 * i / last), C.bud1, 0.5 * seam + 0.3 * rib), grain > 0.5 ? C.bud2 : C.bud1, 0.55 * Math.abs(grain - 0.5) * 2), 0.1), 9, 0);
      }
    });
    for (let i = 0; i < last; i++) for (let j = 0; j < n; j++) { const a = at + i * n + j, b = at + i * n + (j + 1) % n; P.idx.push(a, b, a + n, b, b + n, a + n); }
    for (let k = 0; k < 16; k++) {
      const i = 2 + Math.floor(rnd() * (last - 2)), a = rnd() * 6.283, d = _hdUnit(_hdAdd(_hdMul(U, Math.cos(a)), _hdMul(V, Math.sin(a) * 1.4))), q = skin(prof[i][0] + 0.001 * (rnd() - 0.5), prof[i][1], a, 1.04);
      dart(P, q, dir, d, 0.0005 * size, 0.00036 * size, handLit(k % 3 ? C.bud2 : C.bud1, 0.1));
    }
  }
  // Its flowers in bud, as they stand all winter: a knobbed spike of scurfy beads on
  // a stub. `open(k)`: whether the k-th has opened by now.
  function knob(B, o, dir, n, size, turn, rnd, open) {
    rnd = apart(rnd);
    const C = colours(), [long, wide, run] = T.knob, stub = 0.0016 * size;
    if (!B.whole() && !open) { bead(B.pig, o, dir, (stub + run * n / 7 + long * 0.6) * size, wide * 1.9 * size, handLit(C.bead1, 0.1), handLit(C.bead, 0.1)); return; }
    stalk(B, [o, _hdAdd(o, _hdMul(dir, stub + run * 0.7 * n / 7 * size))], 0.0006 * size, handLit(C.bead1, 0.1));
    for (let k = 0; k < n; k++) {
      const x = n > 1 ? k / (n - 1) : 1, s = size * (0.8 + 0.4 * rnd()), f = handRing(dir, turn + k * 2.4, 1.05 - 0.85 * x + 0.3 * (rnd() - 0.5)), at = _hdAdd(_hdAdd(o, _hdMul(dir, stub + run * n / 7 * size * x * 0.8)), _hdMul(f.r, 0.0006 * size));
      if (open && open(k, at, f)) continue;
      const c = handMix(C.bead, C.bud2, 0.5 * rnd()), prof = [[0, 0.45], [0.35, 1], [0.75, 0.8], [1, 0.15]];
      if (B.whole()) handLathe(B.pig, at, f.t, prof.map(([y, r]) => [y * long * s, r * wide * s]), 5, (y, a) => handLit(handMix(C.bead1, c, 0.35 + 0.8 * y + 0.35 * Math.sin(a * 2 + k)), 0.1));
      else bead(B.pig, at, f.t, long * s, wide * s, handLit(C.bead1, 0.1), handLit(c, 0.1));
    }
  }

  // A buffaloberry's cluster: its flowers stand so close that they are one knot, a thumbnail across and crumbly all over: peach
  // gold crumbs, one in four of them clear yellow, on a heart that is brown where two part (499890722). One smooth ball was a
  // yellow egg, and one whose corners stood out and in by turns a pine cone.
  function puff(B, o, dir, long, rad, C, rnd) {
    const r = apart(rnd), whole = B.whole(), n = whole ? 25 : 5, big = whole ? 1 : 1.6, U = _hdPerp(dir), V = _hdCross(dir, U), mid = _hdAdd(o, _hdMul(dir, long * 0.5)), gap = handLit(handMix(C.scurf, C.outer, 0.45), 0.15);
    handLathe(B.pig, o, dir, whole ? [[0, 0.3 * rad], [0.3 * long, 0.62 * rad], [0.7 * long, 0.55 * rad], [long * 0.9, 0]] : [[0, 0.3 * rad], [0.45 * long, 0.66 * rad], [long * 0.92, 0]], whole ? 6 : 5, () => gap);
    for (let i = 0; i < n; i++) {
      const y = 0.96 - (i + 0.5) / n * 1.7, a = i * 2.39996 + 0.9 * r(), w = Math.sqrt(1 - y * y), out = _hdAdd(_hdMul(dir, y), _hdAdd(_hdMul(U, Math.cos(a) * w), _hdMul(V, Math.sin(a) * w))), x = r(), tone = x < 0.25 ? C.lobe : handMix(C.crumb, C.outer, 1.2 * x - 0.25);
      const at = _hdAdd(mid, _hdAdd(_hdMul(dir, y * long * 0.32), _hdMul(_hdSub(out, _hdMul(dir, y)), rad * 0.42)));
      bead(B.pig, at, _hdUnit(_hdAdd(out, [0.5 * (r() - 0.5), 0.5 * (r() - 0.5), 0.5 * (r() - 0.5)])), (0.0034 + 0.0014 * r()) * big, (0.0017 + 0.0006 * r()) * big, handLit(handMix(C.scurf, tone, 0.45), 0.2), handLit(tone, 0.4));
    }
  }

  // ── the fruit ─────────────────────────────────────────────────────────────
  // One at `c`: `ax` its long axis, foot to tip; `r` and `h` its radius and half
  // its length; `flat`: where its neighbours press it, [the way there, how far
  // off]; `tint(d, y)` its colour.
  function berry(B, c, ax, r, h, flat, tint, ripple, rough, rnd) {
    rnd = apart(rnd);
    const C = colours(), P = B.pig, whole = B.whole(), near = T.round || [14, 8, 5, 4], n = near[whole ? 0 : 2], m = near[whole ? 1 : 3], U = _hdPerp(ax), V = _hdCross(ax, U), base = P.pos.length / 3, ph = rnd() * 6.283;
    const skin = (d, y, k) => _hdAdd(_hdMul(ax, y * h * k), _hdMul(_hdSub(d, _hdMul(ax, y)), r * k));
    for (let i = 0; i <= m; i++) {
      const th = Math.PI * i / m, s = Math.sin(th), y = -Math.cos(th);
      for (let j = 0; j < n; j++) {
        const az = (j + (i % 2) * 0.5) / n * 6.2832, d = _hdAdd(_hdMul(ax, y), _hdAdd(_hdMul(U, Math.cos(az) * s), _hdMul(V, Math.sin(az) * s)));
        const lump = rnd() - 0.5;
        let p = skin(d, y, (i === 0 ? 0.86 : i === m ? 0.93 : 1) * (1 + ripple * Math.cos(5 * az + ph + y) * s + 2 * rough * lump * s)), deep = 0.5 * Math.max(0, -y - 0.4);
        for (const q of flat) {
          const over = _hdDot(p, q[0]) - q[1];
          deep = Math.max(deep, Math.min(1, 1 + over / (0.4 * r)));                  // little light gets between it and its neighbours
          if (over > 0) p = _hdSub(p, _hdMul(q[0], over));
        }
        _hdVert(P, _hdAdd(c, p), handLit(handMix(handMix(tint(d, y), C.shade, 0.55 * deep), lump > 0 ? C.bright : C.under, whole ? (0.35 + 5 * rough) * Math.abs(lump) : 0), T.clear), 9, 0);
      }
    }
    for (let i = 0; i < m; i++) for (let j = 0; j < n; j++) {
      const a = base + i * n + j, b = base + i * n + (j + 1) % n, e = a + n, f = b + n;
      if (i % 2) { if (i) P.idx.push(a, b, f); if (i < m - 1) P.idx.push(a, f, e); } else { if (i) P.idx.push(a, b, e); if (i < m - 1) P.idx.push(b, f, e); }
    }
    // The scales on it: specks, some white, some dark and some of rust.
    for (let k = 0; whole && k < T.specks; k++) {
      const d = _hdUnit([rnd() - 0.5, rnd() - 0.5, rnd() - 0.5]), p = skin(d, _hdDot(d, ax), 1.012);
      if (flat.some((q) => _hdDot(p, q[0]) > q[1] - 0.0004)) continue;
      const t = _hdTurn(_hdPerp(d), d, rnd() * 6.283), w = T.speck * (0.6 + 0.9 * rnd());
      dart(P, _hdAdd(c, _hdSub(p, _hdMul(t, w * 0.5))), t, d, w * 1.2, w * 1.3, handLit(k % 5 < 2 ? C.scale : handMix(C.fleck, C.fleck1, rnd()), 0.1));
    }
  }
  // The light on a glossy berry, painted, for the scene has no sky to reflect.
  function glints(P, c, r, down) {
    const C = colours(), up = _hdMul(down, -1), A = _hdPerp(up), E = _hdCross(up, A), bright = handLit(C.glint, 0.05), dim = handLit(C.bright, 0.2);
    for (let k = 0; k < 3; k++) {
      const az = 0.5 + k * 2.0944, d = _hdUnit(_hdAdd(_hdMul(up, 0.66), _hdAdd(_hdMul(A, Math.cos(az) * 0.75), _hdMul(E, Math.sin(az) * 0.75)))), S = _hdPerp(d), Q = _hdCross(d, S), at = P.pos.length / 3;
      _hdVert(P, _hdAdd(c, _hdMul(d, r * 1.05)), bright, 9, 0);
      for (let j = 0; j < 6; j++) _hdVert(P, _hdAdd(c, _hdMul(_hdUnit(_hdAdd(d, _hdAdd(_hdMul(S, 0.27 * Math.cos(j * 1.0472)), _hdMul(Q, 0.2 * Math.sin(j * 1.0472))))), r * 1.03)), dim, 9, 0);
      for (let j = 0; j < 6; j++) P.idx.push(at, at + 1 + j, at + 1 + (j + 1) % 6);
    }
  }
  // What is left of its flower: the dried tube on its tip with four small lobes, or a star-shaped scar.
  function relic(B, o, ax, kept, size, rnd) {
    rnd = apart(rnd);
    const C = colours(), P = B.pig, turn = rnd() * 6.283;
    if (kept) {
      const L = 0.0056 * size * (0.75 + 0.5 * rnd()), way = _hdUnit(_hdAdd(ax, [0.5 * (rnd() - 0.5), 0.5 * (rnd() - 0.5), 0.5 * (rnd() - 0.5)])), c = handLit(C.husk, 0.15);
      const end = _hdAdd(o, _hdMul(way, L));
      if (!B.whole()) { dart(P, end, _hdMul(way, -1), _hdPerp(way), L, 0.0016 * size, c); return; }
      handLathe(P, o, way, [[0, 0.0005 * size], [L * 0.5, 0.00042 * size], [L * 0.8, 0.0008 * size], [L, 0.00095 * size]], 5, (k) => handLit(handMix(C.husk, C.husk1, k > 0.9 ? 0.5 : 0.15), 0.15));
      for (let k = 0; k < 4; k++) { const f = handRing(way, turn + k * 1.5708, 0.55 + 0.5 * rnd()); dart(P, _hdAdd(end, _hdMul(f.r, 0.0006 * size)), f.t, f.n, 0.0015 * size, 0.0012 * size, handLit(C.husk1, 0.1), handLit(C.husk, 0.1)); }
      return;
    }
    if (!B.whole()) return;
    for (let k = 0; k < 4; k++) { const f = handRing(ax, turn + k * 1.5708, T.gloss ? 1.75 : 1.5); dart(P, _hdAdd(o, _hdMul(ax, 0.00015)), f.t, ax, 0.0011 * size * (T.gloss ? 0.7 : 1), 0.0009 * size, handLit(C.eye, 0.1)); }
  }

  // Berries round a run of twig, pressed together: each is put down beside its
  // own place on the twig, pushed off its neighbours and off the wood until
  // they press by no more than `press`, and flattened where they meet.
  function pack(B, groups, look, down, rnd) {
    const C = colours(), [r0, h0] = T.berry, them = [];
    for (const [from, run, n, hang] of groups) {
      const spin = rnd() * 6.283, axils = Math.max(1, Math.round(n / 2.1));
      for (let i = 0; i < n; i++) {                            // one to three to an axil, and an axil's spread like a hand
        const j = Math.min(axils - 1, Math.floor(i * axils / n)), y = from + (axils > 1 ? run * j / (axils - 1) : 0), s = look.size * (0.84 + 0.26 * rnd());
        const az = sunny(spin + j * 2.4 + (i % 3 - 1) * 1.1 + 0.4 * (rnd() - 0.5)), out = _hdUnit(_hdAdd([Math.cos(az), 0.7 * (rnd() - 0.5), Math.sin(az)], _hdMul(down, hang)));
        const foot = _hdAdd([0, y, 0], _hdMul(_hdUnit([out[0], 0, out[2]]), T.twig * 0.7));
        them.push({ foot: foot, r: r0 * s, h: h0 * s * (0.94 + 0.2 * rnd()), stem: T.stem[0] + (T.stem[1] - T.stem[0]) * rnd() * (0.6 + hang), hang: hang, c: _hdAdd(foot, _hdMul(out, T.stem[0] + h0 * s)) });
      }
    }
    for (let turn = 0; turn < 60; turn++) {
      for (let i = 0; i < them.length; i++) {
        const q = them[i], v = _hdSub(q.c, q.foot), d = _hdLen(v) || 1e-9, reach = q.stem + q.h * 0.95;
        q.c = _hdAdd(q.c, _hdMul(v, 0.3 * (reach - d) / d));                          // on its stalk
        const off = Math.hypot(q.c[0], q.c[2]) || 1e-9, clear = T.twig + q.r * 0.96;     // off the wood
        if (off < clear) { q.c[0] *= clear / off; q.c[2] *= clear / off; }
        for (let j = 0; j < i; j++) {
          const o = them[j], w = _hdSub(q.c, o.c), e = _hdLen(w) || 1e-9, gap = T.press * (q.r + o.r) * 1.05;
          if (e >= gap) continue;
          const push = _hdMul(w, (gap - e) / e * 0.5);
          q.c = _hdAdd(q.c, push); o.c = _hdSub(o.c, push);
        }
      }
    }
    for (const q of them) {
      const ax = _hdUnit(_hdAdd(_hdUnit(_hdSub(q.c, q.foot)), _hdMul(down, 0.5 * q.hang))), flat = [], poor = rnd(), up = _hdMul(down, -1), dead = look.dead > rnd();
      for (const o of them) {
        const v = _hdSub(o.c, q.c), d = _hdLen(v);
        if (o !== q && d < q.r + o.r) flat.push([_hdMul(v, 1 / d), (d * d + q.r * q.r - o.r * o.r) / (2 * d) - q.r * 0.01]);
      }
      const body = dead ? C.dead : handMix(look.body, C.flush, look.flush * poor), foot = _hdSub(q.c, _hdMul(ax, q.h * 0.86));
      stalk(B, handPath(q.foot, _hdUnit(_hdSub(q.c, q.foot)), ax, _hdLen(_hdSub(foot, q.foot)), 2, 1).slice(0, 2).concat([foot]), 0.0005, handLit(C.stalk, 0.15));
      berry(B, q.c, ax, q.r, q.h, flat, (d) => { const u = _hdDot(d, up); return u > 0 ? handMix(body, C.bright, (dead ? 0.15 : 0.6) * Math.pow(u, 1.5)) : handMix(body, dead ? C.dead : C.under, -0.75 * u); }, look.ripple, look.rough, rnd);
      relic(B, _hdAdd(q.c, _hdMul(ax, q.h * (T.gloss ? 1 : 0.92))), ax, rnd() < T.tail, look.size, rnd);
      if (T.gloss && B.whole()) glints(B.pig, q.c, q.r, down);
    }
  }

  // `n` scales strewn on the upper face of a sheet of `rows` by `cols` whose first corner is `from`.
  function scurf(part, from, rows, cols, n, size, c, rnd) {
    const at = (i) => part.pos.slice(3 * i, 3 * i + 3);
    for (let k = 0; k < n; k++) {
      const a = from + Math.floor(rnd() * rows) * (cols + 1) + Math.floor(rnd() * cols), e = a + cols + 1, [p, q, r] = (rnd() < 0.5 ? [a, e, a + 1] : [a + 1, e, e + 1]).map(at);
      let x = rnd(), y = rnd();
      if (x + y > 1) { x = 1 - x; y = 1 - y; }
      const s = _hdSub(q, p), w = _hdSub(r, p), face = _hdUnit(_hdCross(s, w)), t = _hdTurn(_hdPerp(face), face, rnd() * 6.283);
      dart(part, _hdAdd(_hdAdd(p, _hdMul(face, 0.00012)), _hdAdd(_hdMul(s, x), _hdMul(w, y))), t, face, size, size, c);
    }
  }
  // A leaf's blade once it is made: each half swells, so that its midrib lies in a groove, and its edges turn under.
  function swell(part, from, cols, n) {
    const P = part.pos, w = cols + 1;
    for (let i = from; i + cols < P.length / 3; i += w) {
      const half = 0.5 * Math.hypot(P[3 * i] - P[3 * (i + cols)], P[3 * i + 1] - P[3 * (i + cols) + 1], P[3 * i + 2] - P[3 * (i + cols) + 2]);
      for (let j = 0; j <= cols; j++) {
        const u = Math.abs(-1 + 2 * j / cols), k = half * (T.swell[0] * Math.sin(3.1416 * u) - T.swell[1] * u * u);
        for (let a = 0; a < 3; a++) P[3 * (i + j) + a] += n[a] * k;
      }
    }
  }
  // A leaf of its own from `at`, `out` from the shoot and `lean` off it: the plant's
  // own colour for the month, smooth under its scales but for a pale midrib; a
  // buffaloberry's on a rusty stalk, and paler and scurfed beneath.
  function blade(B, at, out, lean, big, rnd) {
    rnd = apart(rnd);
    const fine = T.fine || [9, 4], C = colours(), L = T.leaf, up = [0, 1, 0], c = B.whole() ? hue : T.plain || hue, d = _hdAdd(_hdMul(up, Math.cos(lean)), _hdMul(out, Math.sin(lean))), n = _hdSub(_hdMul(up, Math.sin(lean)), _hdMul(out, Math.cos(lean))), ph = rnd() * 6.283;
    const twist = 0.8 * (rnd() - 0.5), how = { len: L[0] * big, rows: B.n(fine[0], 3), bend: [0.2, -0.2 - 0.5 * rnd()], twist: (x) => twist * x, uv: [1.6, 1.6] }, wide = L[1] * big * (hue[3] || 1);
    if (T.foot) {
      const to = _hdAdd(at, _hdMul(d, T.foot * (0.5 + 0.5 * big)));
      if (B.whole()) handTube(B.pig, [at, to], 0.00055, 3, handLit(C.twigs, 0.1)); else dart(B.pig, at, d, n, T.foot * 1.4, 0.0016, handLit(C.twigs, 0.1));
      at = to;
    }
    const sheet = { wid: wide, cols: B.n(fine[1], 2), profile: handOutline(...T.oval), cup: 0.3 * rnd() - 0.1, wave: B.whole() ? { amp: T.waves || 0.08, k: 1.2, ph: ph } : null }, face = B.leaf.pos.length / 3;
    // (From further off it has no ribs or scales to break it, so it is folded into a light half and a dark one, or it is a paper star.)
    const far = B.whole() ? null : 0.62 + 0.24 * rnd();
    handSheet(B.leaf, at, d, n, Object.assign({}, how, sheet, far ? { cup: 0.9, col: (x, u) => _hdMul(c, far * (0.66 + 0.42 * x) * (u < 0 ? 0.62 : 1)) }
      : { col: (x, u) => _hdMul(c, (0.93 + 0.09 * x) * (1 - 0.05 * Math.abs(u)) * (T.mottle ? 1 + T.mottle * (rnd() - 0.5) : 1)) }));
    if (far) return;
    swell(B.leaf, face, sheet.cols, n);
    handSheet(B.leaf, _hdAdd(at, _hdMul(n, 0.00018)), d, n, Object.assign({}, how, { wid: 0.00075, cols: 1, profile: (x) => 1 - 0.7 * x, col: (x) => _hdMul(c, 1.28 - 0.12 * x) }));
    if (strewn) scurf(B.leaf, face, how.rows, sheet.cols, strewn * big, 0.00045, T.frost, rnd);
    if (!T.pale) return;
    const under = B.leaf.pos.length / 3;
    handSheet(B.leaf, _hdSub(at, _hdMul(n, 0.0002)), d, n, Object.assign({}, how, sheet, { col: (x, u) => T.pale.map((k) => k * (0.86 + 0.28 * rnd()) * (u === 0 ? 0.85 : 1)) }));
    swell(B.leaf, under, sheet.cols, n);
  }
  // Of `of` flowers asked after one by one, just `n` have set, whichever they are.
  const setting = (n, of, rnd) => () => { const yes = rnd() * of-- < n; if (yes) n--; return yes; };
  // A twig cut shorter than its own length is for a branch's picture, where the plant has its own leaves about it.
  const pictured = (o) => o.H < 0.99 * T.len;
  // How large a leaf may be at `y` for the shoot to end where it should: a crown's picture has parts cut to its short shoots.
  const roomOn = (o) => (y) => Math.min(1, (1.2 * o.H - y) / T.leaf[0]);
  // `n` leaves from one place on the shoot: one alone, or a short side shoot's rosette, the inner ones upright.
  function tuft(B, y, n, az, big, rnd, lean) {
    for (let k = 0; k < n; k++) {
      const pair = Math.floor(k / 2), a = az + (T.pairs ? k * 3.1416 + pair * 1.5708 : k * 2.4) + 0.4 * (rnd() - 0.5), inner = T.pairs ? 0.9 * pair : n > 1 ? k / (n - 1) : 0.3;
      blade(B, [Math.cos(a) * T.twig * 0.35, y - 0.001 + (T.pairs ? 0.0004 : 0.0012) * k, Math.sin(a) * T.twig * 0.35], [Math.cos(a), 0, Math.sin(a)], (lean || 1) * (1.2 - 0.85 * inner + 0.3 * (rnd() - 0.5)), big * (1.02 - 0.42 * inner) * (0.88 + 0.24 * rnd()), rnd);
    }
  }
  // A leaf that has dried on its twig: a narrow pale spoon by its node, or a buffaloberry's, curled and hanging.
  function litter(B, y, az, down, rnd, dark) {
    const C = colours(), c = dark ? C.rust : C.litter, c1 = dark ? C.rust1 : C.litter1, f = handRing([0, 1, 0], az, T.pairs ? 1.2 : 0.75), d = _hdUnit(_hdAdd(f.t, _hdMul(down, T.pairs ? 0.7 : 0.15)));
    handSheet(B.pig, _hdAdd([0, y, 0], _hdMul(f.r, T.twig * (T.pairs ? 0.7 : 2.2))), d, f.n, { len: 0.02 + 0.011 * rnd(), wid: T.shed || (T.pairs ? 0.014 : 0.0105), rows: B.n(8, 2), cols: B.n(6, 1), profile: T.pairs ? handOutline(0.6, 0.12, 0.5, 1.1) : handOutline(0.74, 0.1, 0.9, 0.8), bend: [0, 1.9 * (rnd() - 0.3)], cup: 1.9 + 0.7 * rnd(), twist: 1.6 * (rnd() - 0.5),
      col: (x) => handLit(handMix(c1, c, 0.25 + x), 0.35), back: (x) => handMix(c1, c, 0.5 + 0.4 * x) });
  }

  // ── through the year ──────────────────────────────────────────────────────
  // A buffaloberry's twig: what is at each node is there in opposite pairs, each a quarter turn from the last.
  function buildNodes(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % T.variants, bare = st === 'rest' || st === 'bud', male = o.kind === 'male', down = bare ? STEEP : LOW, cut = o.H / T.len, end = o.H * T.stick, nodes = T.nodes[v].filter(([y]) => y < end), room = roomOn(o);
    if (bare) {                                              // the plant's own twig is there to be seen
      const dir = (az, lean) => [Math.cos(az) * Math.sin(lean), Math.cos(lean), Math.sin(az) * Math.sin(lean)];
      nib(B, [0, end, 0], dir(v, 0.12), 1.05, v, rnd);
      nodes.forEach(([y, n, many], i) => {
        const az = v * 0.7 + i * 1.5708, last = i === nodes.length - 1;
        for (const s of [0, 3.1416]) {
          const a = az + s, at = [Math.cos(a) * T.twig * 0.7, y, Math.sin(a) * T.twig * 0.7];
          // At its uppermost nodes a pair of leaf buds, and below them its flowers', in knobs: by spring the first of these are open.
          if (last) nib(B, at, dir(a, 0.24 + 0.2 * rnd()), 0.85 + 0.2 * rnd(), a, rnd);
          else if (rnd() < 0.3) nib(B, at, dir(a + 0.5, 0.3 + 0.3 * rnd()), 0.6 + 0.25 * rnd(), a, rnd);
          if (last && rnd() < 0.5) continue;
          knob(B, at, dir(a, 0.55 + 0.4 * rnd()), many + (last ? 1 : 0), 0.85 + 0.25 * rnd(), a, rnd,
            st === 'bud' ? (k, from, f) => { if (rnd() > 0.55) return false; star(B, from, f.t, 0.85 + 0.25 * rnd(), male, rnd() * 6.283, rnd); return true; } : null);
        }
      });
      if (st === 'rest' && v % 3 === 1) for (let k = 0; k < 2; k++) litter(B, nodes[k % nodes.length][0], v + k * 3.1, down, rnd, v === 4);
      return;
    }
    strewn = T.scales[st] || 0;
    const tip = nodes[nodes.length - 1][0] + 0.0015;
    stalk(B, [[0, -0.003, 0], [0, tip * 0.5, 0], [0, tip, 0]], (k) => T.twig * (1.1 - 0.5 * k), (k) => handLit(handMix(C.wood, C.twigs, 0.2 + k), 0.12), 6);
    const young = st === 'flower' ? 0.55 : st === 'green' ? 0.9 : 1, set = T.set[v].map(([y, ...how]) => [y * cut, ...how]), all = nodes.reduce((n, q) => n + 2 * q[2], 0), sets = setting(Math.round(all * 0.24), all, rnd), seen = st === 'flower' && pictured(o);
    nodes.forEach(([y, n, many], i) => {
      const az = v * 0.7 + i * 1.5708, among = st === 'fruit' && set.some(([from, run]) => y > from - 0.01 && y < from + run + 0.004);
      if (!among && !seen) tuft(B, y, st === 'fruit' ? Math.min(n, 3) : n, az, Math.min(young, room(y)), rnd, st === 'flower' ? 0.85 : st === 'fruit' ? 0.8 : 1);
      for (const s of st === 'fruit' ? [] : [0, 3.1416]) {
        const way = (a, lean) => [Math.cos(a) * Math.sin(lean), Math.cos(lean), Math.sin(a) * Math.sin(lean)], from = (a, up) => _hdAdd([0, y + up, 0], _hdMul([Math.cos(a), 0, Math.sin(a)], T.twig * 0.35));
        if (st === 'flower') {                                  // the knob it stood as all winter, out, under the leaves' feet: by May most are over
          const a = seen ? 1.5708 + (s ? 0.8 : -0.8) + 0.5 * (rnd() - 0.5) : az + s;
          knob(B, from(a, -0.0012), way(a + 0.5 * (rnd() - 0.5), 1.15 + 0.4 * rnd()), many, 0.66, a, rnd, (k, at, f) => { star(B, at, f.t, 0.95 + 0.25 * rnd(), male, rnd() * 6.283, rnd, rnd() < 0.78); return true; });
          continue;
        }
        for (let k = 0; k < many; k++) {
          if (!sets()) continue;                              // June: the first of the fruit, small and green
          const a = az + s + (k - (many - 1) / 2) * 0.5 + 0.3 * (rnd() - 0.5), at = from(a, 0.0016), ax = _hdUnit(_hdAdd(way(a, 0.6 + 0.8 * rnd()), _hdMul(down, 0.4))), h = T.berry[1] * (0.6 + 0.2 * rnd()), c = _hdAdd(at, _hdMul(ax, 0.0025 + h)), tone = handMix(C.unripe, C.unripe1, 0.5 * rnd());
          stalk(B, [at, _hdSub(c, _hdMul(ax, h * 0.9))], 0.0003, handLit(C.stalk, 0.2));
          berry(B, c, ax, h * 0.8, h, [], (dd, q) => handMix(tone, C.scale, 0.12 * q), 0, 0, rnd);
          relic(B, _hdAdd(c, _hdMul(ax, h)), ax, false, 0.7, rnd);
        }
      }
    });
    if (st !== 'flower') nib(B, [0, tip - 0.001, 0], [0.1, 0.995, 0], 0.62, v, rnd);
    if (st === 'fruit') pack(B, set, { size: 1, body: C.ripe, flush: 0.35, ripple: 0, rough: 0, dead: 0 }, down, rnd);
  }
  // A Silver Buffaloberry's: spurs in opposite pairs, each pair a quarter turn from the last, and on them all that it carries, or
  // nothing, and it is a thorn. Its berries hang about their feet.
  function buildSpurs(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % T.variants, male = o.kind === 'male', held = st === 'held', bare = held || st === 'rest' || st === 'bud', down = bare ? STEEP : LOW;
    const cut = o.H / T.len, end = o.H * T.stick, room = roomOn(o), nodes = T.spurs[v].filter(([y]) => y * cut < end - 0.004), way = (az, lean) => [Math.cos(az) * Math.sin(lean), Math.cos(lean), Math.sin(az) * Math.sin(lean)];
    const near = B.whole() && !pictured(o);                    // (from a metre off, and on the crown's own pictures: its clusters whole, its spurs as pale as their twig)
    if (!bare) stalk(B, [[0, -0.003, 0], [0, end * 0.5, 0], [0, end, 0]], (k) => T.twig * (1.1 - 0.45 * k), (k) => handLit(handMix(C.wood, C.twigs, 0.3 + k), 0.12), 5);
    const leaf = (at, az, lean, big) => blade(B, at, [Math.cos(az), 0, Math.sin(az)], lean, big, rnd), set = T.set[v].map(([y, ...how]) => [y * cut, ...how]);
    nodes.forEach(([y0, ...two], i) => {
      const y = y0 * cut, az = v * 0.9 + i * 1.5708;
      for (let s = 0; s < 2; s++) {
        const long = two[2 * s], many = two[2 * s + 1], a = az + s * 3.1416 + 0.25 * (rnd() - 0.5), d = way(a, 1.22 + 0.3 * (rnd() - 0.5)), on = _hdUnit(_hdAdd(d, [0, 0.4 * rnd(), 0]));
        const foot = [Math.cos(a) * T.twig * 0.6, y, Math.sin(a) * T.twig * 0.6], mid = _hdAdd(foot, _hdMul(d, long * 0.5)), tip = _hdAdd(mid, _hdMul(on, long * 0.5));
        stalk(B, [foot, mid, tip], many ? (k) => 0.00105 - 0.0003 * k : (k) => 0.00095 * (1.03 - k), (k) => handLit(handMix(handMix(C.spur, many ? C.spur1 : C.thorn, many ? k : k * k), C.twigs, near ? 0 : 0.7), 0.1), 5);
        if (!many) continue;
        if (bare) {                                             // next year's flowers, and by April the first of them open
          knob(B, _hdAdd(mid, _hdMul(on, long * 0.1)), on, many, 0.92 + 0.2 * rnd(), a, rnd, st === 'bud' ? (k, from, f) => { if (rnd() > 0.35) return false; star(B, from, f.t, 0.9 + 0.2 * rnd(), male, rnd() * 6.283, rnd); return true; } : null);
          if (rnd() < 0.6) nib(B, _hdAdd(tip, _hdMul(on, 0.004)), on, 0.55 + 0.3 * rnd(), a, rnd);
        } else if (st === 'flower') {
          if (near) {
            puff(B, _hdSub(mid, _hdMul(on, 0.0005)), on, 0.0014 * many + 0.002, 0.0046, C, rnd);
            knob(B, mid, on, many, 1.15, a, rnd, (k, from, f) => { if (rnd() < 0.14) return false; star(B, from, f.t, 1.05 + 0.35 * rnd(), male, rnd() * 6.283, rnd, rnd() < 0.18); return true; });
          } else puff(B, _hdSub(mid, _hdMul(on, 0.001)), on, 0.0015 * many + 0.003, 0.0056, C, rnd);
          for (let k = 0; k < 2; k++) leaf(_hdAdd(tip, _hdMul(on, 0.002)), a + (k ? 0.8 : -0.8) + 0.5 * (rnd() - 0.5), 0.4 + 0.4 * rnd(), 0.2 + 0.12 * rnd());
        } else for (let k = 0; k < (many > 7 ? 3 : 2); k++) leaf(_hdSub(tip, _hdMul(on, 0.002 * k)), a + (k - 1) * 1.0 + 0.4 * (rnd() - 0.5), 0.75 + 0.6 * rnd(), Math.min(room(y), 0.62 + 0.36 * rnd()));
        for (let k = 0; st === 'green' && k < 2; k++) {           // the first of the fruit, small and green
          const b = a + (k ? 0.7 : -0.7), ax = _hdUnit(_hdAdd(way(b, 1.0 + 0.5 * rnd()), _hdMul(down, 0.4))), at = [Math.cos(b) * T.twig * 0.7, y + 0.001 * k, Math.sin(b) * T.twig * 0.7], h = T.berry[1] * (0.55 + 0.15 * rnd()), c = _hdAdd(at, _hdMul(ax, 0.0026 + h)), tone = handMix(C.unripe, C.unripe1, rnd());
          stalk(B, [at, _hdSub(c, _hdMul(ax, h * 0.9))], 0.0003, handLit(C.stalk, 0.2));
          berry(B, c, ax, h * 0.92, h, [], (dd, q) => handMix(tone, C.scale, 0.15 * q), 0, 0, rnd);
        }
      }
    });
    if (bare) nib(B, [0, end, 0], way(v, 0.1), 0.95, v, rnd);
    else tuft(B, end - 0.002, st === 'flower' ? 2 : 4, v * 0.9 + 0.8, st === 'flower' ? 0.28 : Math.min(room(end), 0.85), rnd, st === 'flower' ? 0.5 : 0.9);
    if (st === 'fruit' || held) pack(B, set, { size: held ? 0.96 : 1, body: C.ripe, flush: 0.35, ripple: 0, rough: 0, dead: held && v === 3 ? 0.3 : 0 }, down, rnd);
    for (let k = 0; held && k < 1 + v % 2; k++) litter(B, nodes[k % nodes.length][0] * cut + 0.004, v + 1.2 + k * 2.6, down, rnd, v === 4);
  }
  function build(B, o) {
    strewn = (T.scales && T.scales[o.stage]) || 0; hue = (T.grown && T.grown[o.stage]) || T.leaf.slice(2);
    if (T.nodes) { buildNodes(B, o); return; }
    if (T.spurs) { buildSpurs(B, o); return; }
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % T.variants, held = st === 'held', down = held ? STEEP : LOW, cut = o.H / T.len, plan = T.bloom[v].filter(([y]) => y < o.H * T.stick), end = plan[plan.length - 1][0] + 0.002, set = T.set[v].map(([y, ...how]) => [y * cut, ...how]), room = roomOn(o);
    if (held) {
      pack(B, set, { size: 0.96, body: C.ripe, flush: 0.25, ripple: T.ripple[1], rough: T.rough[1], dead: v === 3 ? 0.5 : 0 }, down, rnd);
      if (v % 3 === 1) litter(B, 0.03 + 0.03 * rnd(), v, down, rnd);
      return;
    }
    stalk(B, [[0, -0.004, 0], [0.0003, end * 0.5, 0], [0, end, 0]], (k) => T.twig * (1.1 - 0.45 * k), (k) => handLit(handMix(C.wood, C.twigs, 0.3 + k), 0.12), 5);
    if (st === 'fruit') {
      const among = (y) => set.some(([from, run]) => y > from - 0.012 && y < from + run + 0.008);
      plan.forEach(([y, n], i) => { if (n > 1 || i % 2) tuft(B, y + 0.002, among(y) ? 1 : Math.max(1, n - 1), v * 1.3 + i * 2.4, room(y), rnd); });
      pack(B, set, { size: 1, body: C.ripe, flush: 0.7, ripple: T.ripple[0], rough: T.rough[0], dead: 0 }, down, rnd);
      return;
    }
    const small = st === 'bud' ? 0.62 : 1, all = plan.reduce((n, q) => n + q[2].length, 0), sets = setting(Math.round(all * 0.24), all, rnd), seen = pictured(o);
    plan.forEach(([y, n, what], i) => {
      const az = v * 1.3 + i * 2.4;
      if (!seen || st !== 'flower') tuft(B, y, n, az, Math.min(room(y), small * (i === plan.length - 1 ? 0.8 : 1)), rnd);
      for (let j = 0; j < what.length; j++) {
        // Round the twig in two rings: every other one stands higher and looks up, and the next hangs; under a rosette, not in it.
        const a = sunny(az + j * (n > 1 ? 6.2832 / what.length : 1.35) + 0.35 * (rnd() - 0.5), seen ? 0.85 : 0.5), ring = j % 2 ? 1 : -1, lean = (n > 2 ? 1.5 : 1.32) - 0.36 * ring + 0.4 * (rnd() - 0.5), out = [Math.cos(a), 0, Math.sin(a)];
        const at = _hdAdd([0, y - (n > 2 ? 0.0042 : 0) + 0.003 * ring + 0.002 * (rnd() - 0.5), 0], _hdMul(out, T.twig * 0.7)), dir = [out[0] * Math.sin(lean), Math.cos(lean), out[2] * Math.sin(lean)], s = small * (0.9 + 0.2 * rnd());
        if (st === 'green') {                                                      // about one in four has set
          if (!sets()) continue;
          const ax = _hdUnit(_hdAdd(dir, _hdMul(down, 0.3))), h = T.berry[1] * 0.66, c = _hdAdd(at, _hdMul(ax, 0.0015 + h));
          berry(B, c, ax, T.berry[0] * 0.5, h, [], (d, q) => handMix(C.unripe, C.silver, 0.35 + 0.3 * q), 0, T.rough[0], rnd);
          relic(B, _hdAdd(c, _hdMul(ax, h * 0.9)), ax, true, 0.9, rnd);
        } else if (what[j] === 'F' && st === 'flower') funnel(B, at, dir, s, rnd() * 6.283, down, rnd);
        else club(B, at, dir, s * (what[j] === 'o' ? 0.5 : 0.8 + 0.25 * rnd()), rnd() * 6.283);
      }
    });
  }

  // Its year, from the plant's own months (22k-woodyparts.js woodyYear).
  function stage(p, month, kind) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return '';       // nearly gone, it carries none
    const y = woodyYear(p, month), within = (x) => x !== null && x >= 0 && x <= 1;
    if (within(y.bloom)) return 'flower';
    if (within(y.fruit)) return kind === 'male' ? '' : 'fruit';
    if (y.held && kind !== 'male') return 'held';
    if (y.bloom !== null && y.bloom > 1 && y.fruit !== null && y.fruit < 0) return kind === 'male' ? '' : 'green';
    if (y.bloom !== null && y.bloom < 0 && y.bloom > -1.5 && (this.winter || !y.bare)) return 'bud';
    return this.winter && y.bare ? 'rest' : '';
  }

  for (const key in KINDS) {
    const K = KINDS[key], own = !!(K.nodes || K.spurs), of = (s) => K.carry[s] || K.bare[s] || [0, 0, 0];     // `own`: it is laid along the plant's own twig in winter
    WOODY_MODELS[key] = { key: key, makes: { flowers: true, fruit: true }, spread: K.spread, parts: [{
      name: 'twig', len: K.len, wid: K.wid, variants: K.variants, far: 'cross', tile: K.tile, stage: stage, winter: own, alike: ['rest'],
      sit: { share: (s) => of(s)[0], most: (s) => of(s)[1], ends: (s) => of(s)[2], how: 'along', back: (s) => (K.bare[s] && !own ? 1 : K.leafy[s] || K.leafy), twig: (s) => (K.bare[s] ? '' : 'beside') },
      build: (B, o) => { T = K; build(B, o); },
    }] };
    if (K.sexes) WOODY_MODELS[key].kinds = K.sexes;          // male and female on separate plants
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, KINDS: KINDS };
})();

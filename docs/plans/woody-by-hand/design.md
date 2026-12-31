# Trees and shrubs by hand: the design

F369 (group AB). Written 22 December 2026 from the reading in this folder
(`README.md`). The owner, the same day: "The trees and shrubs work is very
important as is the remaining most common edmonton plants". Forty-four woody
plants are on the region's list (31 shrubs, 10 trees, 2 vines and a woody
groundcover); the owner reviewed 18 and starred four; twelve of the nineteen
plants left in the most-planted tier are woody.

**This is a design. No code was changed in writing it.** Every statement
about the code below was read in the code on 22 December 2026 unless it is
marked as taken from a note; section 8 lists which is which, and what in the
notes turned out to be wrong.

## In short

A woody plant made by hand keeps the body the app already grows for it (its
trunks or stems, its branches, its leafy shoots as cut-out cards) and gets a
**model of its own** that says four things about the species:

1. **its parts**: the things the owner's notes are about (a catkin on its
   twig, a blossom cluster, a fruit cluster, a cone, a seed head), each built
   with the herbs' kit at its true size, set on the crown's own twig ends and
   turned the way the twig runs or hanging from it, changing through the
   year. Close to, a part is itself. Beyond that it is a picture of itself;
2. **its leafy shoot**: its own leaf, on its own twig, as the picture every
   leaf card of its crown wears, through the year, winter twigs included;
3. **its bark**, by how thick the stem is and how high up the plant;
4. **its habit**: the numbers its skeleton is grown by (how thick and how
   crooked its stems are, how they fork, how fine its twigs).

Only the first needs a new layer. The other three are things the present
body reads, a species at a time, where today it reads one of a few shared
pictures or one set of numbers for every shrub.

One plant on the list is different: the **Wild Raspberry** is a patch of
canes with a few hundred large leaves, and is made whole in the herbs' kit,
as the bearberry was.

## The three ways, weighed

**(c) Whole: a made woody species drawn by none of the general layers.**
Not chosen. What the code says:

- A species in `HAND_MODELS` leaves `buildPlants` before any body is chosen
  (`html/scene3d/04-quality.js:677`). It is then no vine's host
  (`noteVineHost` is only called for the general bodies, `04-quality.js:749`
  and `03d-woody.js:750`; a vine on it is fitted to an ellipsoid,
  `22-vines.js:158-162`), and it has no contact shadow (`04-quality.js:815`).
- The kit draws a plant whole when a point 0.6 of the way up it is within
  5 m of the eye, 3 m at the default Detail (`15j-byhand.js:64`, `:650`).
  From the ground a tree over about 11 m never is. Beyond that it is two
  cards whose pictures are at most 384 texels a side
  (`15ia-handcards.js:72`): 1.6 cm a texel on a 6 m shrub, 5 cm on a 20 m
  tree, where a leaf card of the present body is 1 to 3 mm a texel.
  The cards measure how far overhead the eye is from the plant's *middle*
  and take its absolute value (`15ia-handcards.js:127-134`): by the shader's
  own numbers a person standing within 10 m of a 20 m tree is shown the
  picture from above, lying 17 m up, and within 3.5 m the upright card that
  holds the trunk is gone.
- The kit never draws a plant under 0.6 of its grown size
  (`15j-byhand.js:629`). A birch goes in at a quarter of its height
  (`src/scene3d.py:43`, five years of twenty). It would be drawn more than
  twice as tall as the app says it is.
- Whole could not mean leaf by leaf. A grown saskatoon needs 27,729 leafy
  shoots to cover its crown at their true size (measured: the body's own
  plan); the kit's cap for a whole plant is 95,000 triangles
  (`tests/test_hand_models.py:305`). So a made crown would still be cards on
  a skeleton, which is the present body written again for each species,
  without its budgets, its smaller builds for young plants, its exact height
  and width, and the tests that hold them.

What this way is right about is that a made plant needs its own skeleton
rule, its own leafy shoot and its own bark. The design takes all three, as
rows the present body reads.

**(b) By size: a shrub up to about 2 m whole in the herbs' kit.** Chosen for
one plant, and the line is not height. Nineteen of the 44 are 2 m or less. A
1 m shrubby cinquefoil needs 10,971 leafy shoots at life size and a 1.5 m
Woods' rose 2,015 shoots of six seven-leaflet leaves (measured plans): both
are far over the cap. A 1.2 m raspberry is 18 canes (recorded) of a dozen or
so leaves each (an estimate; the count is made in its photographs when it is
built). So the rule is a number, not a word: **a woody plant is made whole
in the kit where the whole plant, at the count of leaves it really carries,
is under the kit's cap**, as `tools/hand_models/check.py` prints it. The
Wild Raspberry passes (70% of test plans, the second most planted of the
44). A note in this folder prices seven more low shrubs as near the line
(leaves alone, 38,000 to 64,000 triangles); that was not re-run here, and
each is priced again when its turn comes. What the kit needs for a woody
plant made whole is in section 3.

**(a) Parts by hand on the body that is there.** Chosen for the other 43.
The body already knows where its twigs end, is exactly as tall and wide as
recorded, is built smaller for a young plant, is what a vine climbs, casts
the shadow of its leaves, and costs the same near and far. What it lacks is
what the owner's notes ask for, and each is an addition at a seam that
exists:

- a flower or fruit is set on a twig's *end point* and knows nothing of the
  twig: the body knows each twig as a line while it is built and keeps only
  the end (`03d-woody.js:596-608`, `:665-667`). That, and a push out from
  the shoot's end by a share of the card's width
  (`15c-woodybloom.js:341`), is why catkins hang in the air beside the
  twigs and every cluster stands upright;
- a cluster is one picture for every species with the same four catalogue
  characters, in one colour (`15c-woodybloom.js:127`, `:305`), and fruit one
  64-pixel picture a form in one colour for the whole season
  (`15d-woodyfruit.js:78-116`, `:166`);
- a leaf is one outline for each leaf-shape *word* (`03d-woody.js:287`):
  seven smooth ovals for a rose and a cinquefoil alike;
- bark is one colour a plant times a grey sheet (`04-quality.js:743`,
  `01b-surface.js:429`), and the sheet does not reach a trunk in a yard at
  all (section 3, the bark increment);
- a shrub's stems are three-sided (`03c-leafy.js:259`), all within a sixth
  of one thickness (`03d-woody.js:513`), smooth curves with no crook in
  them (a clump's from one tight foot), and their side twigs flat strips
  (`:428`).

## 1. What a woody plant made by hand is

The body is two meshes for every plant of a species: wood, and leaves as
cards. A made species adds, for each kind of part it carries this month, one
mesh of **pictures** (two crossed cards a part, four triangles) and, near
the eye only, the **parts themselves**.

| From | Wood | Leaves | Parts | Shadow |
|---|---|---|---|---|
| **1 m** | The body's stems, in the species' bark (increment 3) and round, crooked and forking by its own numbers (increment 7) | The body's cards wearing the species' own leafy shoot (increment 5); from increment 10 the nearest plants draw more, smaller shoots, so a leaf is nearer its true size | **Themselves**: built with the kit, in full within about 1 m (1.4 m at Lifelike) and in a lighter build to 2.6 m (4.2 m at Lifelike), as much larger than life as the leaves round them (below) | The body's: the outline of its leaves. Parts cast none, as flower cards cast none today |
| **4 m** | The same | The same cards | At the default Detail a picture of itself; at Lifelike still itself, in the lighter build | The same |
| **10 m** | The same | The same cards, in their smaller copies | A picture of itself, at the same size | The same |
| **40 m** | The same | The same | The same pictures: a chokecherry's raceme is 4 to 6 pixels tall on a screen 1,080 pixels high, several hundred of them on the crown | The same |
| **Above** | The same | The cards face the sky, as now | A part that lies flat (a cranberry's plate) has a picture from above. One that stands or hangs is two crossed cards and is seen end on as a thin cross: known, and mostly under leaves | The same |

**Where the form changes, and what the eye sees there.**

- **Picture to part, at 2.6 m (4.2 m at Lifelike)**: the same distances at
  which the general flower clusters change today (`NEAR_BLOOMS.reach`,
  `15h-clusters.js:50`), so a made shrub and its neighbour change together.
  The part stands where its picture stood, on the same axis, at the same
  size, and the picture is of that same model (photographed by the herbs'
  own `_hdCardPicture`, `15ia-handcards.js:259`). What changes is that a
  flat picture gains depth, and its light: the picture was taken under an
  even sky, the part is lit by the sun and takes shadow. The picture is
  collapsed in its own shader and never moved (`aGone`), as every other
  near-and-far change in the viewer does it.
- **Lighter build to full build, at about 1 m**: stamens, fur, the gold in
  a flower's middle appear. The count of flowers or berries does not change.
- **Size.** A shrub's leaves are drawn larger than life wherever the
  triangles it may spend buy too few leafy shoots to cover it: 2.4 times on
  a chokecherry at the default Detail, 1.7 at Lifelike, 3 on a saskatoon
  (measured, `measured-bodies.csv`). A part is *built* at its true size.
  Tried here at that size on the real crown (section 8), a chokecherry's
  raceme came out half a leaf long where the photographs show it as long as
  a leaf, and its strings of 8 mm berries were lost among the leaves. So **a
  part is drawn as much larger than life as the leaves of its plant are**,
  near and far alike, from the body's own number (`plan.gain`). It then sits
  among its leaves as it does in the photographs, and the two come down
  together when increment 10 brings the leaves near the eye nearer their
  true size. On a plant out of leaf (a willow in March) the twigs are at
  their true size, so a part is too, near the eye; its picture grows to
  that same factor by three times the reach, so that buds can be seen
  across a yard. The owner should rule on this (section 7).
- **Wind.** Today a blossom card stands still while the leaves it sits
  among swing: at the top of a 4 m saskatoon by about 24 cm at the default
  wind (worked from the shader, `01b-surface.js:291-314`, and the measured
  frame; never seen). A made part, and its picture, are moved exactly as
  the point of the crown they sit on is moved.
- **Leaves do not change with distance** until increment 10.

**Through the year** a part shows what its plant's own months say, never a
month number: bud, flower, fading; green fruit after the last month of
flowering, turning in the month before its months of fruit (on a
chokecherry those are one month, July: green, the first of them red), ripe
in its months, held on the bare twig as long as the catalogue says. The 3D
view has twelve pictures a year (the 21st of each month,
`src/scene3d_window.py:384`), so "progressively" means that each month's
part holds two or three states at once (a willow twig with silver buds and
opened catkins; a string of cherries with red ones among the black), not
that anything moves between months. Nothing here changes a plant's height
or width in any month: a part stands on the body, and the body's size is
the scene's.

## 2. What a species' model is

One row of a table, in the chunk of its family:

```js
WOODY_MODELS['prunus virginiana'] = {
  key: 'prunus virginiana',          // the first two words of the scientific name, lower case
  makes: { flowers: true, fruit: true },  // the general layers it stands in for
  parts: [ raceme ],                 // increment 1: what stands on the crown
  twig: 0.004,                       // increment 1: the narrowest a twig of its body is drawn, metres (gone in V4.63: every twig is drawn at its own thickness)
  spray: { … },                      // increment 5: its leafy shoot through the year
  bark: { … },                       // increment 3: its bark by thickness and height
  habit: { … },                      // increment 7: the numbers its skeleton is grown by (built as rows of 22h-habit.js instead, V4.67)
};
```

**A part** is the unit of the new layer:

```js
const raceme = {
  name: 'raceme',
  len: 0.09, wid: 0.035,             // its size at life, metres: what its build is handed as H and W
  variants: 3,                       // builds that differ (a snowberry's bunches)
  far: 'cross',                      // its picture: 'cross' two side views crossed, 'plate' a top view and a side
  tile: 128,                         // texels a side of one picture; a thin part (a twig) asks for more
  stage(p, month) { … },             // '' when it is not carried; else rest | bud | flower | late | green | turn | fruit | held
  sit: { on: 'ends',                 // 'ends': one at a twig's end; 'along': several down the twig (increment 6)
         share: 0.5, most: 700,      // of the plant's twig ends, outermost first
         how: (stage) => stage === 'flower' ? 'along' : 'hang' },
  build(B, o) { … },                 // the kit's pen; o: {stage, v, H, W, rnd}
};
```

What a builder is promised, and must keep:

- **Its frame.** Metres, true size, its foot at the origin. `+y` is its own
  axis: the way its twig runs (`'along'`), straight down (`'hang'`) or
  straight up (`'up'`). `-z` is the side toward the ground for a part that
  runs along its twig, so a builder bends toward `-z` to droop; for one that
  hangs or stands, `+z` is the way out from the plant.
- **The kit as it is**: `handPen`, `handSheet`, `handLeaf`, `handTube`,
  `handLathe`, `handEgg`, `handFringe`, `handPath`, `handRing`
  (`15j-byhand.js`), the three bodies (`leaf` takes the month's leaf colour,
  `pig` its own colours with a second colour for a sheet's other face,
  `fuzz` hair), `B.n(near, far)` for every count and `B.whole()` for what
  only the nearest get. `handGeometry` builds a part as it is, handed
  `{key: 'prunus virginiana/raceme', build}` and the part's own `len` and
  `wid`; `handMaterial` lights it, with one argument more (section 3).
- **Its year from the plant's own months**: `woodyYear(p, month)` returns
  `{bloom, fruit, held, bare, look}` (`handPhase` over the plant's bloom and
  fruit windows, `fruitInSeason`, `leafless`, the season's look). A chunk
  never compares a month to a number.
- **Its colours from the photographs.** The owner's clicked colours say
  which photograph and which part was meant; a white clicked in shade is a
  grey. The catalogue's `flower_color` and `flower_form`, and every other
  number or word a person sees, are never changed to make a part draw. A
  model may draw what the catalogue has no colour for (a cone, a seed head,
  a birch's catkin): the owner's answer of 20 December to "may fruit and
  seed be drawn for more plants from the colours picked" is yes
  (`docs/feedback/2026-12-21-reference-page-notes.txt`).
- **Budgets**: a full build under 6,000 triangles, a lighter one under 600,
  inside a box a tenth larger than its `len` and `wid`.
- A model is the plant's botanical form and nothing of its uses or its
  meaning to any people (P12).

`woodyModelFor(p)` answers null for a species with no model, at Stylised,
for a plant marked `by_rule`, and for a plant with no body of its own
(`woodyKeyFor`, `crownKeyFor` or `vineReadFor`): each of those is drawn by
the general layers exactly as today.

**Kin share a model as rows**, as the asters do (`15o-aster.js`): the chunk
keeps `const KINDS = {` one row a species `};`, `let T = KINDS[…]`, builders
that read `T`, and ends `for (const key in KINDS) WOODY_MODELS[key] = …`. A
kin of a family already made is a dozen lines.

| Chunk | Family: what its model makes | Plants (`**` starred, `*` reviewed) |
|---|---|---|
| `22m-cherries.js` | a five-petalled blossom in a raceme or bunch, and the berries it becomes | Chokecherry\*\*, Saskatoon\*\*, Pin Cherry, Round-leaved Hawthorn |
| `22n-willows.js` | a length of twig with a catkin at every bud, through bud, flower and seed | Pussy Willow\*\*, Bebb's Willow\*, Basket Willow, Sandbar Willow, Balsam Poplar\*, Trembling Aspen |
| `22o-birches.js` | hanging tassels and cone-like seed catkins | Paper Birch\*\*, Water Birch, Green Alder, Thinleaf Alder, Beaked Hazelnut |
| `22p-roses.js` (V4.66) | one open flower among the leaves, and its hip or seed cup | Woods' Rose\*, Prickly Wild Rose, Prairie Rose, Shrubby Cinquefoil\* |
| `22q-plates.js` (V4.66) | a flat cluster on rays, and its bunch of berries | Highbush Cranberry\*, Low-bush Cranberry, Red Osier Dogwood\* |
| `22r-honeysuckles.js` | tubes and bells in pairs or knots, seated in bracts, and the berries there | Bracted Honeysuckle\*, Common Snowberry\*, Western Snowberry |
| `22s-currants.js` | a hanging string of small flowers, then of berries | the five currants, Wild Gooseberry |
| `22g-conifers.js`, `22t-cones.js` (V4.65) | a needled branch end with thickness; cones | Jack Pine\*, Common Juniper\*, White Spruce, Black Spruce, Tamarack, Creeping Juniper |
| `22u-heaths.js` | urns and berries on small leathery shoots | Velvet-leaf Blueberry, Labrador Tea |
| `22v-oleasters.js` | small flowers and stalkless fruit in the leaf axils of silver shoots | Silverberry\*, Canada Buffaloberry |
| `22w-climbers.js` (V4.69) | the two woody vines: a knot of tubes in a dish of two joined leaves, and its berries; a four-sepalled flower and its plumed seed head | Twining Honeysuckle\*, Blue Clematis\* |
| `15zj-raspberry.js` (a `HAND_MODELS` chunk; built in V4.70) | the whole plant | Wild Raspberry\* |

The families of the 26 plants the owner has not reviewed are from their
catalogue rows, not from photographs: each is confirmed, or moved, when its
photographs are looked at.

**Where the chunks go.** `chunks.js` lists the woody kit's chunks after
`22b-vineleaves.js`, ending with `22k-woodyparts.js`; every chunk between
that one and `23-pond.js` is a family's and must register a model, which a
test holds as `tests/test_hand_models.py` holds it for the herbs. They
cannot go between `15j-byhand.js` and `16-editing.js`: there every chunk
must register a whole plant (`tests/test_hand_models.py:106-110`).

**Several hands at once.** A family is one chunk, and an agent writes its
own chunk, its own scratch folder and its own shots file and nothing else:
no git, no suite, no `pkill`, exactly as `tools/hand_models/batch.workflow.js`
has it. Shared, and edited only by the session that runs a batch, before the
agents start or after they return: `chunks.js` (each new chunk listed first,
holding nothing), the kit's chunks, the bodies (`03d-woody.js`,
`03e-crowns.js`), `04-quality.js`, `01b-surface.js`, every test, every tool,
`woody_shots.json`, `queue.md`, the docs. An increment that changes shared
code is one session's and runs alone. An increment that only adds families
or rows is a batch. One release branch is one increment either way.

## 3. Every change to shared code

Lengths are `wc -l` on 22 December 2026; the limit is 1,000
(`tests/test_architecture_guard.py:88`). **None of the app's Python changes
in any increment**: nothing is added to `build_scene`, the Scene JSON or the
catalogue, so nothing new can reach a network from there. A model is keyed
by the species name the scene already carries.

### Increment 1 (the parts layer)

| File (lines now) | Function | What changes | Who else calls it | After |
|---|---|---|---|---|
| `03d-woody.js` (772) | new `woodySites(P, pts, feet, sxz, sy, floor)` | Every twig end *with where its twig starts*, in the unit frame, outermost first: `[{x, y, z, fx, fy, fz, len}]`, with the body's leaf `gain` beside it. Written to `foliageGeo.userData.sites` (leafy shoots) and `stemGeo.userData.sites` (bare twigs) | new. `woodyEnds` and `userData.crown` are untouched, so every general flower and fruit card stands where it stood | about 795 |
| | `_woodyLeaves(G)` | also pushes each card's foot to `G.feet` (one line beside `G.tips.push`) | `buildWoodyGeo`, `buildCrownGeo` | |
| | `buildWoodyGeo(p, v)` | writes the two `sites`; a twig strip is no narrower than the model's `twig` where the species has one (today `P.H * 0.0026`: 1.6 cm on a 6 m willow, the "dark flat slivers") | `getShrubArch`; `html/woody_probe.html` | |
| | `woodyKeyFor(p)` | the key ends with what the body took from a model, so a plant drawn `by_rule` and a made one of the same species never share a cached body | `buildShrubLayer` (its bucket and the cache are keyed by it: that is the point); `15c`, `15d` and the probe only ask whether it is null | |
| `03e-crowns.js` (395) | `buildCrownGeo(p, v)`, `crownKeyFor(p)` | the same two `sites`, the same key ending | `getCrownArch` and `04-quality.js`'s tree block (keyed by it); `15c`, `15d` (null or not) | about 400 |
| `04-quality.js` (838) | `buildPlants` | after the hand layer and before `buildFlowers(plants`: `buildWoodyParts(plants, month, year, terrain)` (guarded by `window.`), which returns the plants whose flowers and whose fruit it makes; those are left out of `buildFlowers` and `buildFruit` | `permaSetScene` | about 845 |
| `01b-surface.js` (530) | `applyWindShader(shader, strength, stiffness, host)`; `plantMaterial` passes `opts.host` and names it in its cache key | with `host`, a vertex is moved as a point of *another* plant is: where that plant stands, its turn and where on it come from two instanced attributes (`aHost`, `aAt`), by the same formula, after the instance matrix. Without `host`, not one character of the shader changes | `plantMaterial` only | about 558 |
| `15j-byhand.js` (791) | `handMaterial(kind, surf, host)` | a third argument: the same material with `host` sway in place of the plant's own; it is in the cache key | `buildHandLayer`, `_hdPool`, `_hdCardPicture` (all pass two arguments and get what they got) | about 797 |
| `15ia-handcards.js` (479) | new `handCardLit(shader)` | the fourteen lines that light a card "as a plant is" (`:172-188`) move into a function `_hdCardMaterial` calls, so a part's picture is lit by the same rule | `_hdCardMaterial` | about 484 |
| `05-flowers.js` (740) | `permaSnapshot`; `disposeDesignGroup` | a still chooses the near parts first (`woodyPartsNow()`, after `handNearNow();`); a rebuild keeps the parts' pictures and materials (`woodyPartsShared()`) | | about 743 |
| `08-modes.js` (900) | the loop | `if (typeof stepWoodyParts === 'function') stepWoodyParts(t);` after `stepHandModels` | | 901 |
| `chunks.js` (214) | | `22k-woodyparts.js`, `22m-cherries.js`, `22n-willows.js` after `22b-vineleaves.js` | | about 224 |

Not touched in increment 1: `15b-anchors.js` (191), `15c-woodybloom.js`
(363), `15d-woodyfruit.js` (212), `15h-clusters.js` (451), `22-vines.js`
(452), `src/scene_contract.py` (980, twenty lines from the limit). The new
layer calls `nearChoice` (`15h-clusters.js:156`), `handGeometry`, `_hdOwn`
(`15j-byhand.js`), `_hdCardPicture`, `_hdCardBounds`, `handCardCopies`,
`_hdCardSoft` (`15ia-handcards.js`) and `vineHostOf` (`22-vines.js:450`) as
they are.

**Why a new layer and not the two that exist.** The flowers near the eye
(`15h-clusters.js`) are one mesh in one material that tints every vertex
with one colour unless the vertex opts out (`:326-343`, `:412`); a kit part
is up to three meshes (leaf, pigment, hair) with light let through by
vertex and a second colour on a sheet's other face. A snowberry's bell, pink
outside and white inside, is exactly that second colour. The fruit cards
have no near form at all (`15d-woodyfruit.js`). And those two layers'
tests hold their exact lines.

### Later increments, by file

| Increment | File | Function | What changes |
|---|---|---|---|
| 3 bark | `03e-crowns.js` | `_crTube` | writes each wood vertex's turn round its own stem, metres along it and radius there (`B.wd`), which it already computes (`:218-225`) |
| | `03c-leafy.js` (646) | `_lbTube` | the same three numbers, only where the caller's lists have `wd` (its thirteen calls in `03c`, `03h` and `23b` do not) |
| | `03d-woody.js` | `_wdGeometry`, `_wdStrip` | the attribute `aWood`; a strip pads it |
| | `01b-surface.js` | `plantMaterial` (`opts.wood`) | the bark sheet is looked up round *that stem* and along it in metres, and a second look comes in by radius and by height above the ground. Only on a geometry that carries `aWood`; a baked or unread tree keeps the material and the lookup of today |
| | `04-quality.js`, `03d-woody.js` | the bark material and colour of a bucket | from the model where it has a `bark`, else `surfaceMaterial(MAT_PRESETS.bark, …)` as now |
| | new `22e-woodybark.js` | | a species' bark material and sheets |
| 4 raspberry | `15j-byhand.js` | `buildHandLayer` | a model marked `woody` notes itself as a vine's host (`noteVineHost`, with its light geometry), and takes `model.wind` in place of `HAND_WIND` 0.09 (a cane is stiffer than a herb) |
| | `15j-byhand.js` | `handPen`, `handMaterial` | the `leaf` body may carry a colour for its under face (today only `pig` does, `:126-128`, `:499`): a raspberry leaf is white-felted beneath |
| | `04-quality.js` | contact shadows | a made woody plant over 1.2 m gets one |
| 5 leaves | `03d-woody.js` | `_woodyPlan` (takes the plant), `_wdCard` (a picture's place on a sheet), `buildShrubLayer` | the spray is the model's where it has one (as `22b-vineleaves.js:87` already takes a species' own); out of leaf a made species' cards stay, wearing the bare twig's picture, where today they are scaled to nothing (`:745`) |
| | `03e-crowns.js`, `04-quality.js` | `_crownPlan`; the tree block | the same |
| | `01b-surface.js` | `plantMaterial` (`cut.own`, `cut.back`) | a second picture over the leaf's for what is not leaf-coloured (a twig, a bud, a red stalk); a tint for a card's under face |
| | new `22d-woodysprays.js` | | photographs a made leafy shoot into a mask, a relief and that second picture |
| 6 more parts | `22b-vineleaves.js`, `22-vines.js` | `buildVineSprays`, `buildVines` | a vine's shoot ends keep their direction too; a read vine takes a model's spray |
| | `22k-woodyparts.js` | | `sit.on: 'along'` |
| 7 habit | `03d-woody.js` | `_woodyStems`, `_wdAxis`, `_wdChild` | read `G.habit` where the constants are today (`_WD_BASE`, the 0.85 to 1.15 thickness, the 0.55 to 0.95 rad fork, three sides) |
| | `03e-crowns.js` | `_crTrunks`, `_crLimbs` | the same (`TRUNK_PIPE`, the taper to a tenth, `limbCount`) |
| 8 conifers | `03d-woody.js` | `_woodyLeaves`, `_wdCard` | a spray may be two crossed cards |
| 10 near leaves | `03d-woody.js`, `03e-crowns.js`, `04-quality.js`, `01b-surface.js`, new `22f-woodynear.js` | | a second, denser set of leaf cards for the plants nearest the eye, and the first set hidden for them by `aGone` |

`03d-woody.js` would reach about 880 lines by increment 8. If it passes the
limit, the piece that is one thing and moves is the shrub layer
(`buildShrubLayer`, `getShrubArch`, `SHRUB_CACHE`: 95 lines, moved into this
file once already).

**Found on the way: the bark sheet does not reach a trunk in a yard.** The
shader adds an offset from where the plant stands to the position *before*
it takes the angle round the trunk (`01b-surface.js:401`, `:408`). In the
body's own frame, where the plant is one unit tall, a trunk is one or two
hundredths of a unit across and the offset is up to three units, so round
any trunk that does not stand on a 2.70 m grid the angle hardly changes: a
few texels of the sheet's 512 go round the whole trunk, 1.4 on a 20 m birch
standing 5 m and 7 m off the origin (arithmetic from those two lines; a note
in this folder measured the same and photographed it). And
the sheet repeats three times up the plant whatever its height (`:409`): one
repeat is 6.7 m of a birch. Every trunk picture taken so far is of a plant
at the origin. Increment 3 mends this for every read body, made or not: the
five bark classes then show at their true scale on all of them.

## 4. The budget

**Measured today**, through the real viewer in headless Chromium, software
drawn, 22 December 2026: the twenty most planted shrubs and the first five
trees of the list, once each, in one yard, at their grown size. Triangles in
one frame:

| | default Detail | Lifelike |
|---|---|---|
| The 25 bodies (drawn once to the screen and once into the shadow map) | 123,778 | 190,120 |
| Flower cards in May (3,125 cards, 8 meshes) | 9,588 | 9,588 |
| Fruit cards in August (3,576 cards, 8 meshes) | 7,152 | 7,152 |
| Flowers near the eye beside the chokecherry in May (44 or 110 clusters of 890) | 39,160 | 97,900 |
| **A frame across the yard in May** (screen + shadow) | 134,302 + 123,778 = **258,080** | 200,644 + 190,120 = **390,764** |
| The same with those flowers near the eye | 297,240 | 488,664 |
| Draw calls, screen + shadow | 62 + 50 | 62 + 50 |

The frame-rate readout counts the screen's pass only: three.js clears its
counts after the shadow pass (`three.module.js:16446-16452`). The shadow
pass was measured by switching that off for one frame. It is nearly half of
a frame, and every body is in it whatever the eye is near.

**What a part costs**, built under Node with the kit's own functions at the
detail the design asks for (prices, not the models):

| Part | full build | lighter build |
|---|---|---|
| Chokecherry raceme in blossom: 40 flowers round an axis, buds at its tip | 5,772 | 454 |
| The same in fruit: 14 berries on stalks, a point of light on each | 2,084 | 522 |
| Pussy willow twig, 28 cm, nine catkins in bud | 1,587 | 309 |
| The same with the catkins open | 2,721 | 309 |
| Its picture, at any distance | 4 | |

**The caps**, as named numbers in `22k-woodyparts.js`:

- a plant carries at most 900 pictures of parts (3,600 triangles; today at
  most 500 flower cards of 2 or 4 and 400 fruit cards of 2);
- the parts near the eye spend at most **45,000 triangles at the default
  Detail and 100,000 at Lifelike**, nearest first, in front of the eye
  first: what the general clusters spend there today (39,160 and 97,900).
  100,000 buys six full racemes and about a hundred lighter ones; what does
  not fit stays a picture;
- pictures: one sheet of nine views at 128 texels for each part, stage and
  variant, about 0.8 MB with its smaller copies; 32 kept (26 MB).

**The yard with all 25 made**, by arithmetic from the above:

| A frame in May | default Detail | Lifelike |
|---|---|---|
| Bodies, both passes | 247,556 | 380,240 |
| Pictures of parts: ten plants in flower at the cap, 36,000 (9,588 today) | 36,000 | 36,000 |
| **Across the yard** | **about 284,000 (+10%)** | **about 417,000 (+7%)** |
| Parts near the eye, at the cap | 45,000 | 100,000 |
| **Beside a shrub** | **about 329,000 (+11%)** | **about 517,000 (+6%)** |
| With increment 10's nearer leaves, capped at 40,000 and 80,000 | about 369,000 (+24%) | about 597,000 (+22%) |
| Draw calls, screen + shadow | about 92 + 50 | about 92 + 50 |

A made species' pictures are a mesh of its own for each part, where today
eight meshes serve every species: that is where the draw calls come from
(about twenty for ten species in flower, and up to eighteen for the parts
near the eye). The leaves, bark and habit of increments 3, 5 and 7 add no
triangle: a picture on the same cards, three numbers on each wood vertex,
the same budgets. A jack pine drawn with crossed needle sprays would spend
the budget it leaves half unused today (5,610 of 11,333 and 19,333).

**Not measured: a frame rate.** These are triangle counts from a software
renderer. The viewer steps its own Detail down under 22 frames a second
(`28-adapt.js:28`). Whether a tenth more triangles is seen on the laptop the
preview is for is the owner's readout (Ctrl+Shift+F) to say.

## 5. The owner's eighteen notes

Rated on the note; where there is none, on the ticks. **Fully** means the
design has a way to draw everything the note names, and expects a gardener
who knows the plant to call it answered. It is the design's reach, not a
result: every one still has to be built and looked at.

| Plant | The note, word for word | How | |
|---|---|---|---|
| Pussy Willow\*\* | "This one is unqiue in that it has buds that progressively open then turn into green fruit/seed heads. The white buds are the most distinct part of the pussy willow which i selected the colours for as a flower." | A made length of twig on up to 700 of its twig ends, a catkin at each bud out of its dark scale: silver buds in its first month of flower, opened ones among them in its last, green seed heads the month after, in the silver the owner clicked (the catalogue's cream is not changed). Increment 1 | **fully**; the fur is for a real screen |
| Wild Raspberry | "These appear smaller in the pictures than in the graphic." | The whole plant in the herbs' kit at true size: canes standing apart, 3 to 5 toothed leaflets pale beneath, a 1 cm nodding flower, a 1 to 1.5 cm berry (its card is 3.5 cm today). Increment 4 | **partly**: if "these" is the plant, its recorded 1.2 m by 0.9 m is the owner's to change |
| Saskatoon\*\* | none; ticked habit, size, count, cluster | A row of the cherries' model: a 4 to 6 cm raceme of 5 to 12 strap-petalled flowers (today a 15 cm column, and seven round-petalled ones near the eye), on up to 900 shoot ends; berries with their crown on red stalks, green to red to blue-black. Increment 2. Habit: unequal forking stems by numbers, increment 7 | **partly**: three ticks fully, habit by numbers |
| Chokecherry\*\* | "The flowers appear in large dense clusters. The berries are also in clusters but more sparse. Fruit develops from green to red to black. The berries are shiny rather than matte black so this should be reflected." | A cylinder of forty flowers round an axis, at every angle; a sparse hanging string of 8 to 20; green after flowering with the first red in July, black in its fruit months with red among them, dried and held to November; a smooth berry with a painted point of light and a low roughness. Increment 1 | **fully**; true reflection needs a sky the scene does not have |
| Twining Honeysuckle | "This whole plant but especially the flowers need work. Aaron Carlson's photo is a good representation" | One part at each shoot end: the dish of two joined leaves, a knot of two-lipped tubes with stamens standing clear, yellow to orange to red in one knot, then berries in the same dish, then the dry dish. Paired oval leaves, pale beneath. Increment 6 | **partly**: the few slim twining stems are not this design's (a vine is fitted to its host's outline, `22-vines.js`) |
| Woods' Rose | "This one is pretty decent. The leaves could sue work." | Its own leafy shoot: 5 to 7 toothed leaflets, broadest above the middle, stipules, a red stalk (increment 5). Ticks: flowers on side shoots among the leaves, hips with their beak (6); wine-red prickly canes (3, 7) | **fully**; the arching tangle is by numbers |
| Shrubby Cinquefoil | "Petals should be more round than pointy. Leaves could be improved to represent the shape and structure." | One flat flower of five round petals at a shoot end, evenly over the dome, and its brown seed cup held all winter (6). Five narrow silky fingers, not a feather (5). The general petal closes to a fifth of its width at the tip (`15g-petals.js:68`, `:82`): that is the point | **fully** |
| Highbush Cranberry | "Flowers have the distinct false flowers surrounding the actual much smaller flowers in the center of the cluster. Leaves ought to resemble a maple leaf somewhat.  Karannina Schonwetter photo is the best representation." | A plate: 8 to 12 large white sterile flowers round a hundred small cream ones, then a drooping bunch of clear red berries, held as raisins (6). A three-lobed toothed leaf in pairs (5) | **fully** |
| Red Osier Dogwood | none; all eleven ticked | Stems in their own crimson with lenticels and a pale ring at each node, by thickness (3); a flat cluster of four-pointed stars, white berries with a dark dot on red stalks (6); a paired leaf with veins that run to the tip (5); stems forking in twos (7) | **partly**: habit by numbers; "wider than tall" is against its recorded 3 m by 3 m |
| Silverberry | "Should look more branched and like a shrub" | Its habit row: a few crooked trunks that fork to an open crown, in place of twelve posts standing apart (it is drawn as a thicket because its `branching` is `suckering`; the catalogue's word is not changed). Increment 7 | **fully**; the least proven mechanism |
| Common Snowberry | "The outside of the flower petal is pink whereas the inside is white. Not all clusters of berries look the same" | A bell that is one rolled sheet, pink outside and white inside (the kit's second colour); bunches built berry by berry in four variants of count and size, white and not grey. Increment 6 | **fully** |
| Jack Pine | "Needles should be in clumps, The tree form look sparse and deciduous. I'm not sure if the model includes cones" | A branch end as a brush with thickness (two crossed cards of a made needled shoot); more of them, massed at the limb ends; cones of three ages lying along the branches. It includes none today. Increment 8 | **partly**: the massing is by numbers |
| Common Juniper | "The shape is the least accurate aspect as it looks disconnected." | Shoots from the middle out, so no limb shows and no hole is left; prickly brushes for the flat combs; single blue and green berries along the twigs. Increment 8 | **fully**, as the low cushion its recorded size is (asked below) |
| Paper Birch\*\* | "The paper birch has a very unique papery appearance which changes as the plant ages and grows." | Bark by the stem's own thickness: copper and smooth on a young stem, white with dark dashes on the bole, dark fine twigs, a dark rough foot on an old tree; a dark chevron over each limb; curls of paper lifting near the eye. A young tree's thin trunk is young bark without anything more. Increment 3 | **fully**; curls and dashes at a trunk's distance are for a real screen |
| Blue Clematis | "The leaves are more pointy as are the flowers. The flowers should be more open and have a greenish tan centre. The flowers turn into these beautiful pillowy seed heads " | Four long pointed sepals spread wide round a green-tan brush, in the photographs' violet; a silky ball of plumed tails held into winter (the crocus's seed head is made the same way); three stalked pointed leaflets. Increment 6 | **fully** |
| Bracted Honeysuckle | "The flowers are more complex than the current ones reflect. The fruits have coloured petals around it." | One part in the leaf axils through its year: a stalk, two pairs of bracts, two yellow tubes; then two black berries in bracts turned red; then the dry bracts. Increment 6 | **fully** |
| Balsam Poplar | "Tree form is too skinny at maturity. The bark of a mature one is cracked and 2 toned. The flowers are maybe more like catkins that come from buds." | A trunk twice as thick that tapers less, fewer and heavier limbs (7; its 47 cm trunk and thin limbs are estimates, `03e-crowns.js:45`, not recorded numbers). Deep dark furrows between pale ridges on the bole, smooth pale bark above (3). Catkins hanging out of large bud scales, red then yellow (2) | **fully**, if "skinny" is the trunk and limbs (asked below) |
| Bebb's Willow | "It's mostly the way the satkin/flowers sit on the branches that is wrong." | A row of the willows' model: a catkin at every bud along last year's twig, each on a short leafy stalk, standing out every way. Increment 2 | **fully** |

Thirteen fully, five partly, none not. All five that are partly are held
back by the same thing: the habit of the plant, which this design reaches by
numbers on the skeleton that is there and not by a new one.

## 6. The order of work

Each is one release branch, shippable alone, and judged by pictures of each
plant before and after. "Kit" is one session's work on shared code; "batch"
is families made by several hands at once. The numbers are the order, not
branch names: each takes the next `V` branch when it starts.

**Where it stands** (V4.73): increments 1 to 9 are released, so every tree,
shrub and woody vine on the Edmonton list is made, and 10 is answered by 5
(below). 8 was brought forward on the owner's word that the trees matter (the
conifers were the last still painted). What is left is in each release's plan
and in the backlog's row (F369).

| | What | Plants | Kind |
|---|---|---|---|
| **1**, V4.57 and V4.59 | **Parts on the crown** | Chokecherry\*\*, Pussy Willow\*\* | kit |
| **2**, V4.62 | Kin as rows | Saskatoon\*\*, Pin Cherry, Round-leaved Hawthorn; Bebb's\*, Basket and Sandbar Willows, Balsam Poplar's\* catkins | batch (two families) |
| **3**, V4.63 | Bark and stems | Paper Birch\*\*, Balsam Poplar\*, Red Osier Dogwood\*, Woods' Rose\*; the five general barks at their true scale on every read body | kit |
| **4**, V4.70 | A patch of canes, whole | Wild Raspberry\* | kit, small |
| **5**, V4.64 | Leaves: a species' own leafy shoot, winter twigs | Woods' Rose\*, Shrubby Cinquefoil\*, Highbush Cranberry\*, Red Osier Dogwood\*, and every plant made so far | kit, then a batch |
| **6**, V4.66, V4.68 and V4.69 | More parts | the roses and cinquefoil, and the plates (V4.66); the snowberries, the Bracted Honeysuckle\*, the Silverberry\* and Canada Buffaloberry (V4.68); the Twining Honeysuckle\* and the Blue Clematis\*, stems and all (V4.69) | batch (four families) |
| **7**, V4.67 | Habit by numbers | Silverberry\*, Saskatoon\*\*, Red Osier Dogwood\*, Common Snowberry\*, Balsam Poplar\*, Pussy Willow\*\* | kit |
| **8**, V4.65 | Conifers | Jack Pine\*, Common Juniper\*; the spruces, Tamarack, Creeping Juniper | kit, then rows |
| **9**, V4.71 to V4.73 | The rest as rows | the birch family's catkins and the Trembling Aspen's (V4.71); the currants and the gooseberry (V4.72); the heaths (V4.73) | batch |
| 10 | The crown near the eye | every tree and shrub whose leaves are drawn over 1.3 times life (27 of 42 at the default Detail, 20 at Lifelike) | kit |

**Increment 5 was built otherwise than section 2 says.** The spray is not a
key of the species' model: it is a row of its own table
(`html/scene3d/22c-leafrows.js`), so that all 39 broadleaf species with a body
have one and not only the made ones. A crown's card is not one larger shoot but
a whole branch end at life size, which is what increment 10 wanted (no leaf
is drawn over 1.05 times life now), without its second set of cards. What
increment 10 still leaves is a leaf near enough to touch.

The four starred are all touched by increment 3. Eleven of the twelve woody
plants in the most-planted tier by increment 6.

### The first increment

**Its plants: Chokecherry and Pussy Willow.** Both starred, the most
planted (72%) and the fourth (59%), and both notes are wholly about a part.
Two, not one, because the riskiest thing has two halves and one layer must
carry both with no code of its own for either: a part that ends a leafy
shoot and turns from blossom to fruit, and a part that lies along a bare
twig. If one must wait it is the willow: the chokecherry alone proves the
change from picture to part, the year, the wind and the cost.

**What it proves**: that one made thing can stand on the crown the app
grows, in the right place, at the right angle, at the right size among its
leaves, moving with them, through its year; be itself near the eye and its
own picture across the yard; and cost no more near the eye than the
clusters there cost now.

**Files created**

- `html/scene3d/22k-woodyparts.js`, about 500 lines: `WOODY_MODELS`;
  `WOODY_PARTS` (the caps of section 4); `woodyModelFor(p)`;
  `woodyBodyKey(p)` (what `woodyKeyFor` and `crownKeyFor` ended with; `woodyBarkKey(p)` since V4.63);
  `woodyYear(p, month)`; `partFrames(p, month)` (the plant's `sites` carried
  into the scene by the frame `vineHostOf(p)` holds: a point, the twig's
  direction, the way out, and the unit-frame point and strength its sway is
  read from; leafy sites in leaf, twig sites out of leaf);
  `partChoice(near, budget, whole)` (pure: which near parts are full builds,
  which lighter, which stay pictures); `partPicture(model, part, stage, v,
  leafColour, surf)` (the sheet from `_hdCardPicture`, two crossed cards
  that each show one of its side views, and their material: lit by
  `handCardLit`, drawn soft where the canvas can as the herbs' cards are,
  collapsed by `aGone`, moved with its host, grown with distance on a bare
  plant); `buildWoodyParts(plants, month, year, terrain)`;
  `stepWoodyParts(t)`; `woodyPartsNow()`; `woodyPartsShared()`. Every mesh
  it adds carries `userData.part`; the pictures carry the plant's name and
  id for a click, the parts near the eye do not. No `window.perma` hook and
  no control. It must evaluate under Node with the stubs
  `tests/test_hand_models.py` uses.
- `html/scene3d/22m-cherries.js`: the raceme, with the chokecherry's row.
- `html/scene3d/22n-willows.js`: the catkin twig, with the pussy willow's.
- `html/part_probe.html`, about 130 lines, after `cluster_probe.html`.
- `tests/test_woody_parts.py`.
- `tools/hand_models/check_woody.py` (the seconds-long check: every part,
  every stage its year names, every variant, full and lighter, at its own
  size: its year month by month, its triangles, and what is wrong) and
  `tools/hand_models/woody_shots.json` (the herbs' `shots.json` is held to
  `HAND_MODELS` by a test).
- The plan, `docs/plans/V<next>-<slug>.md`, and its sheets.

**Shared code changed**: the table of section 3. Also
`tools/hand_models/shoot.py` (`--woody`: the rows of `woody_shots.json`, and
cameras a shrub needs, which the three it has do not give: at the crown's
surface from 0.7 m and from 0.3 m, at the stems' foot, from 4, 10 and 40 m,
from above; `measuring/near_shots.py` in this folder has the first of
them), `shot.cjs` (parts all themselves, or all pictures, for a side by
side), `kinship.py` and `families.json` (the woody families of section 2,
and what each made plant has: parts, leaves, bark, habit), then `queue.md`
by its script.

**Tests added** (`tests/test_woody_parts.py`)

- Static: every chunk between `22k-woodyparts.js` and `23-pond.js`
  registers a model; a model's key is a catalogue plant with a body of its
  own; `woodyModelFor` is null for `by_rule` and at Stylised; no
  `window.perma` in these chunks; every shader hook they name is in the
  vendored three.js; `buildWoodyParts` is called after `buildHandLayer` and
  before `buildFlowers(plants`; the loop steps the parts behind a `typeof`;
  a still chooses first; a rebuild keeps their pictures.
- Under Node: every part builds in every stage its year can name, every
  variant, both ways, numbers only, inside its box, a lighter build under
  600 triangles and lighter than the full one, a full one under 6,000. The
  year: in its first recorded month of flower a part is `bud` or `flower`,
  in its last `flower` or `late`; two months before it flowers it is not
  in flower; in its fruit months `fruit`, and `green` or `turn` only before
  them; after them `held` no longer than `fruit_held_until`; a plant nearly
  gone carries none. `woodySites` keeps every end, each with a twig of some
  length, outermost first. `partChoice` never passes its budget and takes
  the nearest first.
- In the real viewer (slow tier; `part_probe.html`), the chokecherry in
  May, July, August and October and the pussy willow in March, April and
  May, at both Details: the made plant carries no `bloom_card` and no
  `fruit_card`, and the same plant marked `by_rule` carries them and no
  part; every part's foot is on a site of its body; its axis is along that
  site's twig, or plumb for one that hangs; near the eye the parts shown
  are within the cap and each one's picture is collapsed, and from 12 m
  none is shown and none is collapsed; a sheet is between 1% and 75%
  covered; with the wind turned up and the clock held at two times, a
  part's foot moves across the screen by what the leaf card it sits on
  moves, to within a pixel and a half.
- The cost: the yard of section 4, before and after, both passes, in the
  plan's table.

It ends as every 3D increment does, with `scripts/render_yard.py` and a
look at its sheets, and it writes: its plan and the row in
`docs/plans/README.md`; what to look at in `docs/OWNER_CHECKS.md`; the F369
rows of `docs/ID_LEDGER.md` and `docs/BACKLOG.md`; a row for the new chunks
in `.claude/skills/codebase-map/modules.md`; the woody procedure in the
`hand-models` skill and `scene-3d/models.md`; `tools/hand_models/README.md`;
and this folder's `README.md`, which still says no design is written.

**What its pictures must show**, each before (the same plant `by_rule`) and
after, from the same cameras:

- *Chokecherry, 21 May, from 0.3 m*: a cylinder of about forty
  round-petalled white flowers with gold middles round one axis, buds shut
  at its tip, its foot on the end of a leafy shoot. Not a card, not a string.
- *From 1 m at the crown's surface*: one at the end of most outer shoots,
  each about as long as a leaf, upright, level, arching and drooping; none
  in the air.
- *From 4 m, 10 m and 40 m*: the same clusters, as pictures; from 40 m the
  crown flecked white at least as much as before.
- *21 July*: green berries, the first of them red, on hanging strings
  (before: nothing).
- *21 August, 0.3 m and 1 m*: sparse strings of black berries on red stalks
  with red ones among them, a point of light on each, hanging from the
  shoot with the stalk end uppermost (before: the stalks meet below the
  bunch, and a berry is nearly 4 cm).
- *21 October*: dried strings on bare twigs.
- *Two pictures from 4.0 m and 4.4 m at Lifelike*, either side of the
  change: the clusters in the same places, at the same size.
- *Pussy Willow, 21 March, from 0.3 m*: silver ovals a centimetre long
  sitting on a slender yellow-brown twig out of dark scales, eight or nine
  along its last quarter metre, pointing along it. No flat dark blade under
  the twig.
- *From 1 m, 10 m and 40 m*: the crown silvered along its twigs.
- *21 April*: opened catkins among silver ones on one twig. *21 May*: green
  seed heads among the young leaves (before: nothing).
- *Both, from above.*

## 7. Tests, risks, what is left, and what only the owner's eye can settle

**The guard tests each increment meets**

- `tests/test_architecture_guard.py`: no file over 1,000 lines; the lengths
  of section 3.
- `tests/test_scene_season.py:344`: no chunk compares a month to a number
  (`[mM]onth` then `>=`, `<=` or `===` then a digit). A part's year is
  `woodyYear`.
- `tests/test_bloom_anchors.py:34`: every chunk that steps through a list by
  a stride (`[(k * N + …) % list.length]`) must write `list.length % N ? N :
  1`. The layer takes sites outermost first and does not stride. (This file
  holds the anchors. The rule that `flower_form` is never changed to draw a
  flower is held by `tests/test_tree_habit.py:154` and
  `tests/test_flower_morphology.py:109`.)
- `tests/test_flower_clusters.py`: `15c` and `15h` keep their lines; its
  subjects in the real viewer are *Rosa woodsii* and *Prunus virginiana*,
  marked `by_rule` (`:235`), so they stay the general layer's when both are
  made.
- `tests/test_crown_render.py`: every scene is marked `by_rule` (`:54-55`).
  `tests/test_woody_render.py` uses invented species, which have no model.
  `tests/test_accuracy_render.py:164` marks `by_rule`.
  `tests/test_yard_render.py`'s saskatoon is an unread row, so it has no
  body of its own and no model applies.
- `tests/test_hand_models.py`: nothing of the woody chunks is between the
  kit and `16-editing.js`; every shader hook `15j-byhand.js` names is in the
  vendored three.js (`:148-155`); the kit still asks `handCardsFor(b, ` and
  `handCardsShared()`; every row of `shots.json` is a `HAND_MODELS` model
  (which is why the woody rows have a file of their own); `queue.md` is what
  `kinship.py` writes. The raspberry is a `HAND_MODELS` model and meets all
  of it.
- `tests/test_shrub_habit.py:155-252`, `tests/test_tree_habit.py`,
  `tests/test_shrub_apart.py`, `tests/test_closer_to_life.py`: lines they
  read in `03d-woody.js`, `03e-crowns.js` and `04-quality.js` that must
  stay as written, among them `foliageGeo.userData.crown =`,
  `surfaceMaterial(MAT_PRESETS.shrubLeaf, surf, true, cut)` and
  `foliage.customDepthMaterial = cut.depth`.
- A test of a general layer that reads a real woody species must mark it
  `by_rule` (`tests/_support.py:216`) before that species is made. Every
  mesh the new layer adds carries `userData.part`: the body probes take any
  mesh with a plant's id and no `part` for a body (`html/woody_probe.html:45`).

**Risks**

1. **Nobody has seen any of it on a graphics card.** Whether a part and the
   leaves round it move as one, whether the change from picture to part
   shows, whether fur reads as fur (the kit's hair has read as scratches),
   whether a berry's point of light reads as shine, and what a tenth more
   triangles does to the frame rate, are all judged here from still pictures
   drawn in software.
2. **A made part on an unmade body.** The most ticked fault is habit (11 of
   18), which this design reaches only by numbers, in increment 7; leaves
   are drawn up to three times life until increment 10, the heaviest change
   to shared code, and the parts with them. A raceme that is right may make
   the poles and the big leaves under it look worse than they do now.
3. **The weight on shared code.** Ten shared files over ten increments,
   `03d-woody.js` toward 880 lines of 1,000, and a third near-and-far
   mechanism beside the clusters' and the herbs' to keep in step.

Smaller: a part's picture is photographed when a scene first shows it (27 to
217 ms a part here, in software, the first of them with its shaders; kept
after). A thin part's picture is thinly covered (the willow twig's sheet is
5% covered at 128 texels): such a part asks for a finer picture, as the
grasses do. A part's picture far out on a crown, beside another plant of its
species, can be matched to the wrong plant by the year slider's growth
(`05b-grow.js:113`, by nearest plant: true of today's flower cards too).

**Left undone, on purpose**

- A leaf as geometry on a whole crown. No budget draws it.
- A sky to reflect. A leaf that turns from its edge inward: a plant's leaves
  are one colour for the month (`01d-season.js:101`).
- A vine's twining stems.
- Fewer flowers on a young plant.
- Shrubs off the region's list that nobody has read: they keep the general
  layers.
- Root flare, dead stubs, snow on branches, an animal's landing place on a
  made part.
- Not settled here: a tree already in the yard. It is drawn as its species
  or as a stand-in's crown at its own measured size
  (`src/scene_contract.py:636-662`). As designed it takes that species'
  model like any other plant; whether a stand-in should is for the
  increment that first makes a tree's parts.
- **Two faults of the general layers were found on the way.** Every hanging
  fruit bunch is drawn stalk end down (the picture has its stalk at the top,
  `11-fruit.js:67-76`, and the card is turned over, `15d-woodyfruit.js:187`):
  not this design's to mend, and a one-line mend for the plants nobody
  makes. And the bark sheet (section 3): increment 3 mends it for every read
  body; a baked or unread tree keeps it.

**For the owner's eye only** (each becomes a line in `docs/OWNER_CHECKS.md`
with the increment that builds it): the willow's fur close to and at 3 m;
the chokecherry's black against the light, shiny or not; walking toward a
shrub in blossom, whether anything flashes or jumps at four metres; in a
wind, whether clusters ride with their leaves; whether silver stays silver
and white stays white (white fruit drew grey here); a birch's dashes and
curls from beside the trunk; fine twigs in winter, twigs or flicker; the
frame rate beside five made shrubs.

**Questions only the owner can answer** (answered 22 December 2026, word
for word in `docs/feedback/2026-12-22-trees-and-shrubs-five-answers.txt`:
**1** "get both sexes made and mix them", so a plant is one or the other by
where it stands and a model may have `kinds` a part differs by; **2**
"enlarged to match"; **3** "not sure", still open; **4** "I think the trunk
and limbs"; **5** "low spreading form". The questions as they were put:)

1. **Pussy willow, Bebb's willow, balsam poplar and juniper carry male and
   female on separate plants.** The pussy willow note is a female's year
   (silver bud, then green seed heads); the cluster photograph picked is a
   male's (yellow anthers). One plant can show one. Should every pussy
   willow be the one in the note, or should plants be one or the other by
   where they stand? Until it is answered increment 1 draws the note's.
2. **A shrub's leaves are drawn up to three times their true size, and the
   design draws its blossom and fruit as much larger**, so that they sit
   among the leaves as they do in the photographs. At their true size they
   look small beside those leaves, and the fruit is hardly seen (tried
   here). Is that right, or true size whatever the leaves are?
3. **Wild Raspberry, "These appear smaller in the pictures than in the
   graphic"**: the flowers and fruit, or the plant itself (recorded 1.2 m
   tall and 0.9 m across)?
4. **Balsam Poplar, "too skinny"**: the trunk and limbs, which is how the
   pictures were read here, or the crown's width (recorded 12 m on 25 m)?
5. **Common Juniper**: the upright form or the low spreading one? Both were
   picked; its recorded size (1.5 m tall, 2.25 m across) is the low one.

## 8. Checked and not checked

**Read in the code by the writer of this design, 22 December 2026**

- `04-quality.js`: `MAT_PRESETS` `:400-425`; `buildPlants` `:653-837` (hand
  first `:677`; routing `:680-691`; the tree block `:698-768`, bark
  material `:728`, one bark colour `:743`, noting the host `:749-754`, bare
  leaves `:756`; shrubs `:772`; vines `:800`; contact shadows `:815-827`;
  the hand layer and its filter `:829-832`; flowers `:834`; fruit `:836`).
- `03d-woody.js`, whole: budgets `:43-48`; tiers `:58-63`; a spray by leaf
  word `:287`; the gain `:406-410`; a shoot as a line `:430`, `:515`; stems
  `:466-529`; cards `:534-588`; `woodyEnds` `:596-608`; the key `:612-618`;
  wood with no `uv` `:620-630`; the body `:636-674` (twig width `:641`);
  the layer `:701-769` (leaf material `:724-726`, leaves down `:745`).
- `03e-crowns.js`, whole: `TRUNK_PIPE` `:45`; needles `:90-149`; the
  branchlet `:155-176`; `_crTube` `:215-235`; trunks `:253-286`; limbs
  `:290-338`; key and body `:342-382`. `03c-leafy.js:259-278`.
- `01b-surface.js`, whole: bark classes `:42-61`; wind `:272-317`; the bark
  lookup `:396-410` and brightness only `:429-430`; the material cache
  `:481-498`. `01c-leaves.js`, whole. `01d-season.js:28-108`.
- `15b-anchors.js`, `15c-woodybloom.js`, `15d-woodyfruit.js`,
  `15h-clusters.js`, whole. `11-fruit.js:25-100`, `:186-253`.
  `15g-petals.js:44-135`. `15f-nodding.js:50-62`. `05-flowers.js:270-340`,
  `:513-535`, `:577-614`, `:703-718`.
- `15j-byhand.js` and `15ia-handcards.js`, whole. `15x-bearberry.js`, whole.
- `22-vines.js:1-180`, `:330-452`. `22b-vineleaves.js`, whole.
- `05b-grow.js:25-125`. `20c-brush.js:30-130`. `08-modes.js:792-797`.
  `02-plants.js:240-318`. `01-core.js:12-30`, `:148-156`, `:174-180`,
  `:244-312`, `:336-348`. `28-adapt.js:24-60`. `chunks.js`, whole.
  `html/vendor/three/three.module.js:16425-16460`.
- `src/shrub_habit.py`, `src/tree_habit.py`, whole.
  `src/scene_contract.py:500-668`, `:850-915`. `src/scene3d.py:36-110`.
  `src/scene_season.py:55-80`, `:150-175`. `src/scene3d_window.py:378-388`.
- Tests: `test_hand_models.py`, `test_bloom_anchors.py`, whole;
  `test_architecture_guard.py:66-172`; `test_scene_season.py:300-366`;
  `test_flower_clusters.py:150-321`; `test_crown_render.py:1-110`;
  `test_woody_render.py:1-130`; `test_shrub_habit.py:155-255`;
  `test_tree_habit.py:140-170`; `test_flower_morphology.py:96-125`;
  `test_yard_render.py:262-292`, `:556-590`, `:800-816`;
  `tests/_support.py:205-232`.
- Tools: `check.py`, `shoot.py`, `shot.cjs`, `kinship.py`, `families.json`,
  whole; `batch.workflow.js:1-110`. `html/yard_probe.html:150-172`.
- `data/plants_master.json`: the rows of seven plants (Chokecherry, Pussy
  Willow, Saskatoon, Paper Birch, Wild Raspberry, Jack Pine, Blue Clematis).

**Measured again here** (scripts in a scratch folder that a restart clears;
increment 1 writes its own):

- All 44 bodies through the real viewer, with `measuring/measure.cjs`:
  253,740 triangles at the default Detail and 402,328 at Lifelike in 89
  meshes, as `map-crowns.json` says. The sums for twenty shrubs and five
  trees from `measured-bodies.csv`: 123,806 and 190,118, as it says.
- The yard of section 4: new. Scenes from `scripts/model_references.py
  scene_for` for each plant (the real `build_scene`), set on a grid, pushed
  into the viewer; triangles and draw calls from `renderer.info` with and
  without its reset between the two passes.
- `measuring/kit_costs.cjs`: prints what `notes-bark-and-kit.md` records.
- The six prices of parts in section 4: new, by the same method.

**Tried here**, in a throwaway page of the real viewer, with nothing in the
repository changed:

- The herbs' picture-taker photographs a part as it is.
  `handGeometry({key, build}, stage, 0, 2, len, wid)`, `_hdCardBounds` and
  `_hdCardPicture` were called on three parts built with the kit (the
  raceme, the fruit string and the willow twig of section 4). Each gave a
  sheet of nine pictures with its smaller copies, 22%, 30% and 5% covered,
  and the raceme's reads as a raceme at 128 texels.
- Parts were set on a real chokecherry's own leafy shoot ends, each turned
  along its shoot (700 racemes in May) or hung plumb from it (500 fruit
  strings in August), and on a pussy willow's bare twig ends in March (383
  twigs of nine buds). The shoot ends and their directions were read back
  from the corners of the body's leaf cards, which is what `woodySites`
  will hand over; for the bare willow the direction had to be guessed,
  because the body keeps only a twig's end. In May the shrub reads as a
  chokecherry in blossom, its clusters at every angle and on their shoots.
  At true size the clusters are half a leaf long and the fruit is lost:
  hence the rule of section 1. In March the willow reads as twigs lined
  with silver, and the body's flat twig strips show dark beside them: hence
  the `twig` number.
- Not tried: a picture in a part's place, the change between the two, the
  wind, the cost of the whole layer.

**Looked at** (pictures drawn in software, in the scratch folder): the
chokecherry and the pussy willow as drawn now, near and far, the owner's
photographs for those two, and the trials above. The first two show what
`notes-asks.md` says of them.

**Taken from the map or a note and not checked**

- What the photographs show for the other sixteen reviewed plants
  (`notes-asks.md`), and so the sizes and counts quoted from it.
- That a birch's trunk shows 1.4 texels of bark off the origin and 1,925 at
  it: the arithmetic was redone by hand from the two lines; the script was
  not run and no trunk was photographed here.
- Which low shrubs fit the kit's cap at their true leaf counts
  (`notes-bark-and-kit.md` 11b), and the counts of catalogue rows with no
  flower characters or no fruit colour.
- A young plant's figures (`map-crowns.json`, fact 35).
- `03b-trees.js` (the Stylised trees), `09-models.js`, `10-inspect.js` and
  `06` to `07` were not read: Stylised draws no made part.
- The vendored three.js beyond the lines cited. So the design leans on no
  attribute being absent: a material that reads `aHost` or `aWood` is only
  ever put on a geometry that carries it, as the leaf relief is only asked
  for where a geometry has a `uv` (`04-quality.js:625`).
- The families of the 26 plants nobody has reviewed.
- Nothing was seen on a graphics card, and no frame rate was measured.

**Found wrong**

- `map-crowns.json` (fact 46, limit 8) says `tests/test_crown_render.py`
  names the ten native trees and sets no `by_rule`, so making a tree would
  take the test's subjects. It marks every scene `by_rule` since V4.55
  (`:40`, `:54-55`), and `tests/test_hand_models.py:123-126` holds that.
- The map and `notes-bark-and-kit.md` give `15ia-handcards.js` as 399
  lines. It is 479 since V4.56. `tests/test_hand_models.py` is 672 lines,
  and the notes' line numbers into it are stale.
- "3 woody vines" (the task as set, this folder's README): the list holds
  two vines and a woody groundcover, creeping juniper. The map says so.
- `CLAUDE.md` cites `tests/test_bloom_anchors.py` for the rule that
  `flower_form` is never changed to draw a flower. That file does not
  mention `flower_form`. The two tests named in section 7 hold it, as
  `notes-blossom-and-fruit.md` says.
- `notes-bark-and-kit.md` corrects two of its own earlier statements in its
  section 11 (three colour helpers are not exported; a trunk made with the
  kit does not get a right bark lookup while it is instanced). Both
  corrections hold; the earlier text in sections 5 and 7 does not. Its 11c
  calls the present leaf cards "finer than a millimetre a texel": a card is
  128 texels across 14 to 39 cm on the shrubs worked out here (twice the
  leaf's length times how much larger than life it is drawn,
  `03d-woody.js:299`, `:549`), so 1 to 3 mm; the map's 1.9 mm for a
  saskatoon is right.
- Everything else leaned on from the three notes held where it was checked.

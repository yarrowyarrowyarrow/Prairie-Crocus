# Before any 3D work: what to read (moved from CLAUDE.md, V3.90)

This was a bullet in CLAUDE.md's design-philosophy section, loaded into every
session. It is the reading list for the 3D preview and the plant models: which
plans hold the review, the owner's decisions, the readings of every model
against its photographs, and what is still open.

[`docs/plans/V3.43-the-3d-preview-reviewed.md`](../../../docs/plans/V3.43-the-3d-preview-reviewed.md) —
**the 3D preview's review and its eight increments** (V3.43 to V3.50, F260–F267). Read it
before any 3D work: the findings, what each increment is for, the owner's decisions and the
guardrails. It is the handover, and it lifts the V3.17 freeze on the preview (G4). 3D-1
(V3.43), 3D-2 ([V3.44](../../../docs/plans/V3.44-getting-to-3d.md)), 3D-3
([V3.45](../../../docs/plans/V3.45-your-yard-not-a-green-field.md)) and 3D-4
([V3.46](../../../docs/plans/V3.46-a-timeline-you-can-believe.md)) are built, and 3D-5
([V3.52](../../../docs/plans/V3.52-a-plan-that-survives-its-preview.md)) and 3D-6
([V3.53](../../../docs/plans/V3.53-light.md), light: `html/scene3d/01e-light.js`, the owner approving
from its sheet, D6). 3D-8 shipped ahead of 3D-7
([V3.84](../../../docs/plans/V3.84-the-laptop-it-is-for.md), the laptop it is for); 3D-7 (F266, big
trees and full beds) is still open in `docs/ID_LEDGER.md` and needs Blender. **Fetch the `V*` branches before trusting the hook's proposed branch**: it
counts only refs the clone has, and proposed V3.50 when V3.50 and V3.51 were on the server. **For the plant models**, read
[V3.48](../../../docs/plans/V3.48-models-against-photographs.md) first: all 250 Edmonton natives were read
against their iNaturalist reference photographs, and what each sheet showed (the photographs to
use, a score, the faults) is in `data/fetched/model_review.json`
(`scripts/model_review.py summary`); the plan ranks what to fix next. **Then read
[V3.62](../../../docs/plans/V3.62-the-models-read-again.md)**: all 250 re-read after the rebuilds (V3.48's
reading kept under `earlier`, `model_review.py compare`), the ranking of what is still wrong, and
why the shrubs look alike; [V3.63](../../../docs/plans/V3.63-shrubs-you-can-tell-apart.md) did the shrubs'
leaf colours, crown outlines (`SHRUB_CROWN_SHAPES`) and fruit as cards held into winter
(`html/scene3d/15d-woodyfruit.js`, `fruit_held_until`); [V3.64](../../../docs/plans/V3.64-leaves-heads-and-spikes.md)
gave every native a leaf colour, drew daisy heads at least 3 cm and facing out, and dense spikes
as cards (`html/scene3d/15e-heads.js`); [V3.65](../../../docs/plans/V3.65-mats-vines-and-big-leaves.md)
drew the mats as leafy shoots (no plate), big ternate leaves divided twice, opposite leaves as
turning pairs, and 40 wildflowers' clusters at the size read (`head_length_cm` on a wildflower).
[V3.66](../../../docs/plans/V3.66-leafy-stems-and-a-fresh-reading.md) gave a leafy wildflower's stems
leafy-shoot cards (`html/scene3d/03g-stemleaves.js`) and read all 250 again (mean 5.50): its
"Still wrong" table is the current ranking; [V3.67](../../../docs/plans/V3.67-flowers-you-can-see.md) opened
the branched wildflowers' tops and made their flowers readable (`HEAD_COVER`, `LOOSE_MIN_M`).
[Its second sitting](../../../docs/plans/V3.67-the-lowest-models.md) (pass `V3.67b`) reworked the 39 at 4
or below by cause: hanging flowers (`head_attitude` on a wildflower, `15f-nodding.js`),
umbrellas, fronds and thin tufts (`03h-leafyforms.js`, which now holds the rosettes and tufts),
water plants by their parts (`23b-pondforms.js`), vines over their host's near side, a woody
mat filed as a groundcover (`shrub_habit.WOODY_MATS`); a third sitting (`V3.67c`) took five of
the six left at 4 or less up (herbaceous vines as a few stems, `VINE_LEAFLETS` by genus; the
jack pine stays at 4); mean 5.86, the plan's tables the ranking. **A flower layer never steps
through anchors by a fixed stride** (`(k * 7 + seed) % n` stacked 14 anchors' clusters on two):
write `n % 7 ? 7 : 1`, which `tests/test_bloom_anchors.py` holds.
**A flower recorded by its characters is drawn whatever its `flower_form`**, which stays the
pollinator logic's: never change it to make a flower show.
[V3.49](../../../docs/plans/V3.49-shrubs-from-their-own-stems.md) did the shrubs and
[V3.50](../../../docs/plans/V3.50-trees-and-vines-from-their-photographs.md) the trees and vines,
[V3.51](../../../docs/plans/V3.51-grasses-sedges-and-rushes-by-their-heads.md) the grasses, sedges and rushes;
still open: the arrowheads, pond-lily and floating marsh-marigold (`23-pond.js`), the
horsetails, prickly-pear, leaf colour for the plants read before V3.51, cones.

## Since V3.67: the preview as a place (V3.98 to V4.29)

The list above stops at the plant models. The work since has been on the
preview itself, and **it is active: the owner is perfecting the 3D through
January 2027**. Read these before changing how the window behaves:

- [V3.98](../../../docs/plans/V3.98-the-3d-polish-review.md), **the polish review**: an outside 3D and
  UI review, each ask read against the code and put into the workflow.
  [V3.100](../../../docs/plans/V3.100-from-a-demo-to-a-place.md) is the owner's own walk through the
  preview ("like a demo and I want to work toward a final product") and the plan the releases
  after it follow.
- **The window**: [V3.99](../../../docs/plans/V3.99-the-camera-moves-the-walker-stays.md) (camera
  moves), [V4.02](../../../docs/plans/V4.02-three-doors.md) and
  [V4.03](../../../docs/plans/V4.03-the-three-doors-built.md) (Look, Walk and Fly),
  [V4.04](../../../docs/plans/V4.04-beside-the-map.md) (beside the map),
  [V4.16](../../../docs/plans/V4.16-fewer-buttons.md) (fewer buttons: the owner wants no new controls).
- **The Flyover**: [V4.18](../../../docs/plans/V4.18-the-flyover-presents.md) (it is the presentation
  mode), and [V4.23](../../../docs/plans/V4.23-where-the-features-meet.md) (where two features met).
- **The walker and the gardener**: [V4.14](../../../docs/plans/V4.14-a-gardener-in-the-garden.md) (a
  gardener built in code), [V4.29](../../../docs/plans/V4.29-benches-a-fire-ring-and-the-walkers-way.md)
  (the walker faces his way, benches as benches) and
  [V4.98](../../../docs/plans/V4.98-a-person-and-a-bench.md) (a man out of a library of people, and a
  bench he sits on; the ones built in code are gone).
- **The living garden and time**: [V4.05](../../../docs/plans/V4.05-the-list-and-the-month.md) to
  [V4.13](../../../docs/plans/V4.13-a-net-and-a-journal.md) (the list and the month, creatures with
  somewhere to go, the year slider growing the plants, the net and the journal).
- **Houses**: [V4.15](../../../docs/plans/V4.15-the-house-working.md) and
  [V4.17](../../../docs/plans/V4.17-houses-by-rule.md) (windows, doors and paint by rule).
- **The ground from the fine heights**: [V4.26](../../../docs/plans/V4.26-the-ground-under-the-3d.md)
  (F204, shipped in part), with [V4.25](../../../docs/plans/V4.25-a-big-designs-year-tick.md) for what
  a year tick costs on a big design.
- **The owner's 3D notes, word for word**: `docs/feedback/2026-12-12-owner-3d-notes.txt` (and
  `docs/feedback/2026-12-11-3d-and-ui-polish-spec.txt`, the review V3.98 read). Start there for
  what the owner sees and wants next.

## Since V4.34: surface, read at an insect's distance

[V4.34](../../../docs/plans/V4.34-closer-to-life.md) is the first release to photograph the walker,
the flyer and the plants from as close as the fly view puts the eye, and its finding is the one to
carry: **every reading above scored form from two metres; what an insect sees is surface**, which no
reading had scored. It rebuilt the gardener (lofted parts, until V4.98) and the insect you fly
as (`06c-flyer.js`: from its parts, by its record; the insects of the yard have had bodies of their own since
[V5.30](../../../docs/plans/V5.30-insects-with-bodies-of-their-own.md)), and gave every plant a surface: petals with an
outline, a curve and a pigment by a triangle budget (`15g-petals.js`), a blade's midrib, veins and
fold in the shader (`01c-leaves.js applyLeafRelief`), and a painted relief beside every card
(`03d-woody.js cardShade`). Its *How far from 9.8* is the ranking of what is left: a cluster is
still a flat card; the baked crowns carry no place-on-leaf (F266); the form faults of V3.67c stand.
**To look as closely as it did**, drive the real viewer with Playwright (pre-installed for Node):
load `scene3d.html` from a server over `html/`, push a scene made by `render_yard.scene`, set
`camera.position` and `controls.target` by `page.evaluate`, and screenshot. Drop the interval whose
source contains `nextRung` before the page loads, or the software renderer steps Detail down
mid-shoot and the pictures are not Lifelike.

## For any flower work: the road to 9.8 (V4.35)

[The road to 9.8 for flowers](../../../docs/plans/V4.35-the-road-to-9.8-for-flowers.md) is the
programme the owner asked for and **the handover for every flower increment**: what 9.8 means, the
seven parts a flower is scored on (by its lowest), ten steps in order (F362 to F371, backlog group
AB), and what each needs from the owner. [V4.35](../../../docs/plans/V4.35-flowers-near-the-eye.md)
did step 1: a flower cluster near the eye is its flowers (`15h-clusters.js`), the card beyond.
[V4.41](../../../docs/plans/V4.41-a-flower-has-a-back.md) did step 4: a flower has a back
(`15i-backs.js`: a cup of bracts, a calyx, a neck; a column, cone or ball by genus) and stands on
what holds it (one head to a stem tip, the rest of a spray on stalks from the stem as drawn).
**The owner holds every flower step until their review is done** (20 December 2026): read
`BACKLOG.md`'s *Waiting on the owner* before starting one.
**The owner picks reference photographs on an artifact** (`tools/flower_refs/README.md` names it and
says how a session reads the picks): since V4.36 for every part of every native (flower, its side,
cluster, fruit, leaf, bark, whole plant, winter), with colours clicked off a photograph, the owner's
favourites and five decisions asked once. Read the picks before reading any plant, keep the owner's
notes word for word, and treat a picked colour as a proposal to check, not a measurement.

## Since V4.48: plants made by hand

**The procedure is its own skill, `hand-models`** (the order, the commands, what every first
build got wrong); this section says what a model is.

A species with a model in `HAND_MODELS` (`15j-byhand.js`, the kit, and a chunk a family of plants) is
drawn whole, through its year, by that chunk and by none of the general layers. **It is drawn three ways,
by where the eye is:**

- **whole**, within `HAND_NEAR.reach` (5 m at Lifelike, 3 m at the default Detail) and a budget of
  triangles (`HAND_NEAR.tris`, 1.7 times as many since V5.32): the model's full geometry, in pools that copy the
  light mesh's matrix each frame.
  The threads work it out before the eye is there (V4.90, `28m-near.js`); until it has come
  the plant stays its card;
- **as a card beyond that** (V4.54, remade in V4.61, `15ia-handcards.js`): the whole model photographed
  once from where a yard is looked at from (eight sides from a walker's eye, seven from 42 degrees up, one
  from overhead) onto one sheet, and which way every leaf faces onto another; then one card, bent so that
  each of its rows stands where the plant's own parts on that row do, showing the picture nearest to
  where the eye is and lit by the second sheet. The owner asked for it: *"Models look good in 3d up close.
  Would like them to look better at a distance too."* A plant shows one picture at a time and passes to
  the next in a quarter of a second. A model's chunk holds two things for its card, each only where it is
  so: `card: { texel: 0.0025 }` where its blades are a millimetre or two wide (every plant gets 2.8 mm a
  texel), and `card: { each: true }` where its variants are its sexes, so each has pictures of its own.
  A plant up to 65 cm tall is looked down on by whoever stands beside it, so its pictures from above are as large
  as those from the side (`HAND_CARD.low`, V5.32); a taller one's are half as large. Whether the sun reaches it is
  asked at eight places about each corner of each row (V5.35, F577): asked once, at its top, a far bed was lit to
  the soil in the evening, and asked for each pixel it takes its own plant's shadow as streaks. Look at a change of
  its light against a low sun as well: measured from beside it alone, V5.35's first far beds were straw from there.
  `tools/hand_models/far.py` measures a far picture beside the whole plant;
- **as a patch of itself, where it spreads** (V5.32, F572, `15ie-patch.js`): a plant that creeps, runs or seeds
  itself, or is a ground cover, fills its own circle with shoots as its summers go by (`patch`, `src/scene3d.py`).
  How many a full patch is comes from how much ground the model hides, and `tools/hand_models/patches.py --write`
  writes it after the model. A shoot is the plant's own in everything: what is pressed, pulled, grown and leant;
- **a woody plant is not made whole** (V4.57): it keeps its body (`03d-woody.js`, `03e-crowns.js`) and
  its species' model in `WOODY_MODELS` gives it parts made with the same kit, set on the crown's own twig
  ends by `22k-woodyparts.js` (the body now keeps each end *with where its twig starts*:
  `userData.sites`). Within the flower clusters' own reach a part is itself, beyond it a picture of itself
  on crossed cards; both are moved as the point of the crown they sit on is moved, and the general flower
  and fruit cards leave that plant out. A model with `kinds` (a willow's sexes, `22n-willows.js`) has each
  plant be one of them by where it stands. `docs/plans/woody-by-hand/design.md` has the whole design;
- **its bark is a row in `WOODY_BARKS`** (V4.63, `22e-woodybark.js`): patterns with no colour
  (`02f-bark.js`) worn from one thickness of wood to the next, so a birch is copper when young, white
  when grown and dark at its foot, by the year slider and nothing else. A species with no row wears its
  class (`BARK_LOOKS`) in its recorded colour. A twig is a strip that faces the eye at its true
  thickness;
- **its leaves are a row in `22c-leafrows.js`** (V4.64): a crown's card is a branch end built leaf by leaf
  at life size (`22d-woodysprays.js`), photographed once for each state of the year and lit by which way
  each leaf faces (`22f-spraylook.js`), as the made herbs' far pictures are. A species with no row takes
  its genus's or its leaf shape's. How plainly its small veins show is the row's `fine` (V5.17): most
  leaves', drawn plainly, are stripes. Flowers and fruit sit on those twigs, at life size too, and a plant
  whose parts are made by hand is photographed with them on its branch ends;
- **how it branches is a row in `HABITS`** (V4.67, `22h-habit.js`): a skeleton grown from its leafy ends
  back to the ground, forking wherever its wood divides, each length as thick as what it carries. A
  species with no row takes its genus's or its growth form's; a mat, a conifer and a plant `by_rule` keep
  the older skeleton. A tree whose trunk divides low into arms as good as trunks says so (`split`, V5.02:
  the American Elm);
- **a conifer's needles are a row in `22g-conifers.js`** (V4.65), built into the same pieces, so its
  pictures and its light are the leaves'. The same row says how its limbs are borne: in tiers clothed
  along their length (`tier`), or low along the ground (`low`, a juniper). Where the catalogue's word for
  an outline is too coarse the row draws its own (`tier.shape`, V5.16): a lodgepole pine's column and a
  balsam fir's spire are both "conical" or "oval" there;
- **its leaves have a face, and its inside is dark** (V4.84), and neither is a chunk's to build. A leaf
  bulges between its veins, has their fine net and shines by its surface (`LEAF_SKIN`, `01c-leaves.js`),
  all read through its own `uv`. How much sky reaches each part is worked out from the model's triangles
  and from the plants beside it (`15ib-handdepth.js`): paint no dark middle. A model says `skin`
  ('glossy', 'pubescent', 'glaucous') where the catalogue's `leaf_surface` is blank and its photographs
  show it;
- **the light geometry**, the same build with fewer of everything, is drawn as nothing (`aGone`) and is
  the plant's **shadow and handle**: it casts, a click picks it, the year slider grows it, the walker's
  brush leans it. Keep it cheap; nobody sees it.

A plant marked `by_rule` is drawn by the general layers whatever is made for it: a probe's and a picture
tool's switch (V4.53), never `build_scene`'s. **Read the owner's notes first**
(`docs/feedback/2026-12-21-reference-page-notes.txt`, 73 plants, word for word, and
`docs/feedback/2026-12-22-kin-together-and-the-distance.txt`).

The index rows in `docs/plans/README.md` say what each shipped. What nobody has seen on a
graphics card is listed for the owner in docs/OWNER_CHECKS.md.
